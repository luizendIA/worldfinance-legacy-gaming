// WordFinance | SPDX-License-Identifier: GPL-3.0-or-later
using System;
using System.IO;
using System.Diagnostics;
using System.Windows.Forms;
using System.Drawing;
using System.Linq;
using System.Text;
using System.Security.Cryptography;
using System.Collections.Generic;

class Polaris : Form {
    static readonly string home = AppDomain.CurrentDomain.BaseDirectory;
    static readonly string prefs = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"WordFinance","Polaris","perfil.txt");
    const string expected = "8c4bbe6f272c128a4612dcd96f8ad7404d27091ff6501dc262a66ee906ed3692";
    TextBox engine = new TextBox(), game = new TextBox();
    CheckBox dual = new CheckBox(), big = new CheckBox();
    Label status = new Label();
    static string Hash(string path) {
        using(var f=File.OpenRead(path)) using(var h=SHA256.Create())
            return BitConverter.ToString(h.ComputeHash(f)).Replace("-","").ToLowerInvariant();
    }
    static void Need(string path) {
        if(!File.Exists(path)) throw new FileNotFoundException("Não encontrei " + path);
    }
    static ProcessStartInfo Profile(string runtime, string title, bool two, bool large) {
        var dir=Path.GetDirectoryName(runtime);
        var info=new ProcessStartInfo(runtime, "run \""+title+"\" --console series-s --execute --unimplemented trap");
        info.WorkingDirectory=dir;
        info.UseShellExecute=false;
        foreach(var key in info.EnvironmentVariables.Keys.Cast<string>().Where(x=>x.StartsWith("VICTORY_", StringComparison.OrdinalIgnoreCase)).ToList())
            info.EnvironmentVariables.Remove(key);
        var fields=new Dictionary<string,string> {
            {"GAME_DIR",Path.GetDirectoryName(title)},{"DATA_DIR",Path.Combine(dir,"data")},{"CACHE_DIR",Path.Combine(dir,"cache")},
            {"OUTPUT","1280x720"},{"WINDOW_MAX",large?"1280x720":"640x360"},{"RENDER_SCALE","0.5"},
            {"UPSCALER","6"},{"TEXTURE_MAX","512"},{"EMU_INDEXED","1"},{"EMU_VS_CULL","1"},
            {"VRAM_BUDGET_MB","3400"},{"VRAM_MARGIN_MB","256"},{"LATE_WAIT_LISTS","1"},
            {"SKIP_FILE",Path.Combine(home,"perfil.txt")},{"IGPU_FG",two?"2":"0"}
        };
        if(two) {
            fields["D3D12_ADAPTER"]="Radeon RX 570 Series";
            fields["IGPU_FG_DEVICE"]="igpu";
            fields["IGPU_ADAPTER"]="RX 570";
            fields["IGPU_FG_FLOW"]="1";
            fields["IGPU_FG_MIN_FPS"]="0";
        }
        foreach(var p in fields) info.EnvironmentVariables["VICTORY_"+p.Key]=p.Value;
        return info;
    }
    static void Validate(ProcessStartInfo p,string title) {
        Need(p.FileName); Need(title); Need(Path.Combine(p.WorkingDirectory,@"D3D12\D3D12Core.dll"));
        foreach(string item in new[]{@"shaders.rpf",@"levels.rpf",@"pack\story000\story000.rpf"})
            Need(Path.Combine(Path.GetDirectoryName(title),item));
        Need(Path.Combine(home,"perfil.txt"));
        if(!Path.GetFileName(title).Equals("game_scarlett_master.exe",StringComparison.OrdinalIgnoreCase) ||
           !Path.GetFileName(p.FileName).Equals("victory.exe",StringComparison.OrdinalIgnoreCase))
            throw new Exception("Confira os dois executáveis selecionados.");
        if(Hash(p.FileName)!=expected)
            throw new Exception("Esta versão aceita apenas o executável Old Wolf 0.3.2 testado. Consulte o README.");
    }
    void AddField(string label,TextBox box,int y,string filename) {
        Controls.Add(new Label { Text=label, Left=22, Top=y, Width=545,Height=24 });
        box.SetBounds(22,y+26,430,30);box.ReadOnly=true;Controls.Add(box);
        var btn=new Button {Text="Escolher…",Left=460,Top=y+24,Width=108,Height=32};
        btn.Click+=(s,e)=>{using(var dialog=new OpenFileDialog {Filter=filename+"|"+filename,Title=label}) {
            if(dialog.ShowDialog()==DialogResult.OK) box.Text=dialog.FileName;
        }};
        Controls.Add(btn);
    }
    void StartGame() {
        try {
            if(Process.GetProcessesByName("victory").Length!=0) throw new Exception("Já existe uma sessão aberta.");
            if(engine.Text==""||game.Text=="") throw new Exception("Selecione os dois arquivos antes de continuar.");
            var p=Profile(engine.Text,game.Text,dual.Checked,big.Checked);
            Validate(p,game.Text);
            Directory.CreateDirectory(Path.GetDirectoryName(prefs));
            File.WriteAllLines(prefs,new[]{engine.Text,game.Text,dual.Checked.ToString(),big.Checked.ToString()});
            Process.Start(p);
            Close();
        } catch(Exception ex){ MessageBox.Show(ex.Message,"WordFinance",MessageBoxButtons.OK,MessageBoxIcon.Warning); }
    }
    Polaris(){
        Text="WordFinance | Polaris AMD 1.0"; Font=new Font("Segoe UI",10);
        ClientSize=new Size(596,443);FormBorderStyle=FormBorderStyle.FixedDialog;
        MaximizeBox=false;StartPosition=FormStartPosition.CenterScreen;
        Controls.Add(new Label { Text="Polaris AMD   /   360p", Font=new Font("Segoe UI",16,FontStyle.Bold),Left=20,Top=13,Width=550,Height=39 });
        Controls.Add(new Label {Text="Perfil experimental independente. Selecione arquivos locais de confiança.", Left=22,Top=57,Width=558,Height=32});
        AddField("Old Wolf 0.3.2",engine,95,"victory.exe");
        AddField("GTA VI • pasta com os dados completos",game,162,"game_scarlett_master.exe");
        dual.SetBounds(22,230,550,28); dual.Text="Duas RX 570 • interpolação 2× na segunda placa";Controls.Add(dual);
        big.SetBounds(22,264,550,28);big.Text="Janela maior para ler os textos • limite de 1280 × 720";big.Checked=true;Controls.Add(big);
        status.SetBounds(22,302,550,51);status.Text="A interpolação pode causar artefatos. Os FPS reais podem continuar baixos. Salve seu trabalho antes de iniciar.";Controls.Add(status);
        var shortcut=new Button {Text="Criar atalho na área de trabalho",Left=22,Top=365,Width=277,Height=48};
        shortcut.Click+=(s,e)=>{try{
            var dst=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory),"WordFinance - Polaris AMD.lnk");
            if(File.Exists(dst)) throw new IOException("Já existe um atalho com esse nome.");
            dynamic sh=Activator.CreateInstance(Type.GetTypeFromProgID("WScript.Shell"));
            dynamic link=sh.CreateShortcut(dst);link.TargetPath=Application.ExecutablePath;
            link.WorkingDirectory=home;link.Save();status.Text="Atalho criado. Mantenha esta pasta no mesmo local.";
        }catch(Exception ex){status.Text=ex.Message;}};
        Controls.Add(shortcut);
        var run=new Button {Text="Iniciar",Left=319,Top=365,Width=249,Height=48,BackColor=Color.FromArgb(10,85,77),ForeColor=Color.White,FlatStyle=FlatStyle.Flat};
        run.Click+=(s,e)=>StartGame();Controls.Add(run);
        if(File.Exists(prefs)){
            var a=File.ReadAllLines(prefs);
            if(a.Length==4){engine.Text=a[0];game.Text=a[1];dual.Checked=a[2]=="True";big.Checked=a[3]=="True";}
        }
    }
    [STAThread] static int Main(string[] args) {
        if(args.Length>0) {
            if(args.Length!=3 || args[0]!="--check") return 2;
            try {
                foreach(bool two in new[]{true,false}) foreach(bool big in new[]{true,false}) {
                    var p=Profile(args[1],args[2],two,big);
                    Validate(p,args[2]);
                    if(p.EnvironmentVariables["VICTORY_IGPU_FG"]!=(two?"2":"0") ||
                       p.EnvironmentVariables["VICTORY_WINDOW_MAX"]!=(big?"1280x720":"640x360")) return 3;
                }
                return 0;
            }catch {return 1;}
        }
        Application.EnableVisualStyles();Application.Run(new Polaris());return 0;
    }
}
