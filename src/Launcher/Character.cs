using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;
using static Native;

sealed partial class Wiki {
 Panel? charHost, charSide;
 WebView2? character;
 static bool IsCharacter(Uri u)=>u.Scheme=="https"&&u.Host=="account.aq.com"&&u.IsDefaultPort&&u.UserInfo==""
  &&u.AbsolutePath.Equals("/CharPage",StringComparison.OrdinalIgnoreCase)
  &&!string.IsNullOrWhiteSpace(System.Web.HttpUtility.ParseQueryString(u.Query)["id"]);

 void CloseCharacter(){
  if(charHost==null)return;
  if(opened)Toggle();
  var host=charHost;var side=charSide!;
  character=null;charHost=charSide=null;
  SuspendLayout();
  Controls.AddRange([status,tools]);
  host.Dispose();side.Dispose();
  if(!inWorld)Hide();
  tab.Visible=true;Follow();ResumeLayout(true);
  if(inWorld&&IsWindow(game))SetForegroundWindow(game);
 }

 void ItemLink(string url,WebView2 origin){
  if(character!=origin||!Uri.TryCreate(url,UriKind.Absolute,out var u)||u.Host!="aqwwiki.wikidot.com"
   ||u.Scheme is not ("https" or "http")||!u.IsDefaultPort||u.UserInfo!="")return;
  BeginInvoke(new Action(()=>{
   if(character!=origin||ending)return;
   pending=u.AbsoluteUri;
   if(!opened)Toggle();
   else if(ready){OpenDestination(pending);pending=null;}
   else if(web==null)LoadWiki();
  }));
 }

 static bool IsWebLink(Uri u)=>u.Scheme is "http" or "https" && u.UserInfo.Length==0 && u.Host.Length!=0;
 static bool IsWikiLink(Uri u)=>u.Host=="aqwwiki.wikidot.com"&&u.IsDefaultPort;

 async void OpenPage(Uri u,bool isChar){
  if(charHost!=null)CloseCharacter();
  if(opened)Toggle();
  SuspendLayout();
  tab.Visible=false;Region=null;Bounds=Screen.FromHandle(game).Bounds;
  charHost=new Panel{Dock=DockStyle.Fill};
  charSide=new Panel{Dock=DockStyle.Right,Width=width,Visible=false};
  charSide.Controls.AddRange([status,tools]);
  Controls.AddRange([charHost,charSide]);
  var bar=new Panel{Dock=DockStyle.Top,Height=45,Padding=new Padding(6,5,6,5)};
  var close=new Button{Dock=DockStyle.Right};
  StyleButton(close,"×",46,isChar?"Fechar Char Page":"Fechar página",CloseCharacter);
  var title=new Label{Dock=DockStyle.Fill,TextAlign=ContentAlignment.MiddleLeft,ForeColor=tab.ForeColor,AutoEllipsis=true,Text=isChar?"  Char Page   •   account.aq.com":"  "+u.Authority};
  bar.Controls.AddRange([title,close]);
  var msg=new Label{Dock=DockStyle.Fill,TextAlign=ContentAlignment.MiddleCenter,Text=isChar?"Carregando Char Page…":"Carregando página…"};
  var v=character=new WebView2{Dock=DockStyle.Fill,DefaultBackgroundColor=BackColor,Visible=false};
  charHost.Controls.AddRange([v,msg,bar]);
  ResumeLayout(true);
  if(!Visible)Show(new GameOwner(game));
  Activate();
  if(!isChar){await LoadGameLink(u,v,title,msg);return;}
  try{
   string profile=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"MugetsuWiki","Perfil");
   var env=await CoreWebView2Environment.CreateAsync(null,profile,new CoreWebView2EnvironmentOptions{AreBrowserExtensionsEnabled=true});
   if(character!=v)return;
   await v.EnsureCoreWebView2Async(env);if(character!=v)return;
   var core=v.CoreWebView2;
   core.Settings.IsPasswordAutosaveEnabled=false;core.Settings.IsGeneralAutofillEnabled=false;
   core.Settings.AreDevToolsEnabled=false;core.Settings.IsWebMessageEnabled=false;
   core.IsMuted=true;
   core.DownloadStarting+=(_,e)=>e.Cancel=true;
   core.PermissionRequested+=(_,e)=>e.State=CoreWebView2PermissionState.Deny;
   core.NewWindowRequested+=(_,e)=>{e.Handled=true;ItemLink(e.Uri,v);};
   core.NavigationStarting+=(_,e)=>{
    if(Uri.TryCreate(e.Uri,UriKind.Absolute,out var next)&&IsCharacter(next))return;
    e.Cancel=true;ItemLink(e.Uri,v);
   };
   core.NavigationCompleted+=(_,e)=>{
    if(character!=v||e.WebErrorStatus==CoreWebView2WebErrorStatus.OperationCanceled)return;
    msg.Visible=!e.IsSuccess;v.Visible=e.IsSuccess;
    if(!e.IsSuccess)msg.Text="Falha ao abrir a Char Page. "+e.WebErrorStatus;
   };
   var addon=await GetAddon(core.Profile);
   if(character!=v)return;
   if(!addon.IsEnabled)await addon.EnableAsync(true);
   if(character==v)core.Navigate(u.AbsoluteUri);
  }catch(Exception ex){if(character==v)msg.Text="Falha ao abrir a Char Page. "+ex.Message;}
 }
}
