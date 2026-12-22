using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;

sealed partial class Wiki {
 async Task LoadGameLink(Uri initial,WebView2 view,Label title,Label message){
  bool Current()=>!ending && character==view && !view.IsDisposed;
  void Fail(string reason){
   if(!Current())return;
   view.Visible=false;
   message.Text="Não foi possível abrir a página. "+reason;
   message.Visible=true;
  }
  try{
   var folder=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"MugetsuWiki","Links");
   var env=await CoreWebView2Environment.CreateAsync(null,folder);
   if(!Current())return;
   var options=env.CreateCoreWebView2ControllerOptions();
   options.IsInPrivateModeEnabled=true;
   await view.EnsureCoreWebView2Async(env,options);
   if(!Current())return;
   var core=view.CoreWebView2;
   var settings=core.Settings;
   settings.IsPasswordAutosaveEnabled=false;
   settings.IsGeneralAutofillEnabled=false;
   settings.AreDevToolsEnabled=false;
   settings.AreDefaultContextMenusEnabled=false;
   settings.IsWebMessageEnabled=false;
   settings.AreHostObjectsAllowed=false;
   core.DownloadStarting+=(_,e)=>e.Cancel=true;
   core.PermissionRequested+=(_,e)=>e.State=CoreWebView2PermissionState.Deny;
   core.LaunchingExternalUriScheme+=(_,e)=>e.Cancel=true;
   core.BasicAuthenticationRequested+=(_,e)=>e.Cancel=true;
   core.WindowCloseRequested+=(_,_)=>{
    if(Current())BeginInvoke(new Action(()=>{if(Current())CloseCharacter();}));
   };
   core.NewWindowRequested+=(_,e)=>{
    e.Handled=true;
    if(!Current()||!e.IsUserInitiated||!Uri.TryCreate(e.Uri,UriKind.Absolute,out var next)||!IsWebLink(next))return;
    if(IsWikiLink(next)){ItemLink(next.AbsoluteUri,view);return;}
    BeginInvoke(new Action(()=>{if(Current())core.Navigate(next.AbsoluteUri);}));
   };
   core.NavigationStarting+=(_,e)=>{
    if(!Current()||!Uri.TryCreate(e.Uri,UriKind.Absolute,out var next)||!IsWebLink(next)){e.Cancel=true;return;}
    if(IsWikiLink(next)){e.Cancel=true;ItemLink(next.AbsoluteUri,view);return;}
   };
   core.SourceChanged+=(_,_)=>{
    if(Current()&&Uri.TryCreate(core.Source,UriKind.Absolute,out var current)&&IsWebLink(current))
     title.Text="  "+current.Scheme+"://"+current.IdnHost+(current.IsDefaultPort?"":":"+current.Port);
   };
   core.NavigationCompleted+=(_,e)=>{
    if(!Current()||e.WebErrorStatus==CoreWebView2WebErrorStatus.OperationCanceled)return;
    if(!e.IsSuccess){Fail(e.WebErrorStatus.ToString());return;}
    message.Visible=false;
    view.Visible=true;
   };
   core.Navigate(initial.AbsoluteUri);
  }catch(Exception ex){Fail(ex.Message);}
 }
}
