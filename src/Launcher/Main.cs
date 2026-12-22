using System.Net;
using System.Text.RegularExpressions;
using System.Text.Json;
using System.Diagnostics;
using System.Runtime.InteropServices;
using Microsoft.Web.WebView2.Core;
using Microsoft.Web.WebView2.WinForms;
using static Native;

static class Native {
 public delegate void Events(nint hook,uint ev,nint hwnd,int obj,int child,uint thread,uint ms);
 [DllImport("user32.dll")] public static extern nint SetWinEventHook(uint first,uint last,nint mod,Events cb,uint pid,uint tid,uint flags);
 [DllImport("user32.dll")] public static extern bool UnhookWinEvent(nint hook);
 [DllImport("user32.dll")] public static extern bool GetWindowRect(nint hwnd,out Rect r);
 [DllImport("user32.dll")] public static extern bool IsIconic(nint hwnd);
 [DllImport("user32.dll")] public static extern bool IsWindow(nint hwnd);
 [DllImport("user32.dll")] public static extern bool IsZoomed(nint hwnd);
 [DllImport("user32.dll")] public static extern bool SetForegroundWindow(nint hwnd);
 [DllImport("user32.dll")] public static extern bool SetWindowPos(nint h,nint after,int x,int y,int w,int height,uint flags);
 [DllImport("user32.dll")] public static extern bool ShowWindowAsync(nint hwnd,int cmd);
 [DllImport("user32.dll",EntryPoint="GetWindowLongW")] public static extern int Style(nint hwnd,int index);
 [StructLayout(LayoutKind.Sequential)] public struct Rect {public int l,t,r,b;}
 public static Rectangle Area(nint h){GetWindowRect(h,out var r);return Rectangle.FromLTRB(r.l,r.t,r.r,r.b);}
 public static void MoveGame(nint h,Rectangle r)=>SetWindowPos(h,0,r.X,r.Y,r.Width,r.Height,0x14);
}
sealed class GameOwner(nint h):IWin32Window { public nint Handle=>h; }
sealed partial class Wiki:Form {
 internal static readonly string dir=Path.Combine(AppContext.BaseDirectory,"Core");
 internal static readonly string GameFile=Path.Combine(dir,"AQW2Core.exe");
 internal static readonly string AddonDir=Path.Combine(dir,"Enhanced");
 // WebView2 identifies unpacked extensions by their absolute Windows path.
 static readonly string AddonId=string.Concat(Convert.ToHexString(System.Security.Cryptography.SHA256.HashData(
  System.Text.Encoding.Unicode.GetBytes(char.ToUpperInvariant(AddonDir[0])+AddonDir[1..])))[..32]
  .Select(c=>(char)('a'+Convert.ToInt32(c.ToString(),16))));
 internal static async Task<CoreWebView2BrowserExtension> GetAddon(CoreWebView2Profile profile){
  var extensions=await profile.GetBrowserExtensionsAsync();
  return extensions.FirstOrDefault(x=>x.Id==AddonId)??await profile.AddBrowserExtensionAsync(AddonDir);
 }
 const string StartPage="http://aqwwiki.wikidot.com/";
 readonly nint game;
 readonly Process proc;
 readonly Events events;
 nint watch,focusWatch,restoreWatch,showWatch,hideWatch;
 [DllImport("user32.dll")] static extern nint GetForegroundWindow();
 [DllImport("user32.dll")] static extern bool IsWindowVisible(nint window);

 readonly Button tab=new Medallion();
 readonly FlowLayoutPanel tools=new();
 readonly Label status=new();
 readonly ToolTip tips=new();
 WebView2? web;
 string ext="";
 [DllImport("user32.dll")] static extern bool GetClientRect(nint hwnd,out Rect r);
 [DllImport("user32.dll")] static extern bool ClientToScreen(nint hwnd,ref Point p);
 void PlaceButton(){
  Point origin=Point.Empty;
  if(!GetClientRect(game,out var r)||r.r<150||r.b<100||!ClientToScreen(game,ref origin))return;
  double sx=r.r/960d,sy=r.b/550d,s=Math.Min(sx,sy);
  if(r.r!=1920||r.b!=1080)sx=sy=s;
  int size=Math.Clamp((int)Math.Round(23*s),16,90);
  double padX=(r.r-960*sx)/2,padY=(r.b-550*sy)/2;
  int x=origin.X+(int)Math.Round(padX+17.5*sx);
  int y=origin.Y+(int)Math.Round(padY+28.5*sy);
  // Keep the entire medallion below the native FPS counter.
  int clear=origin.Y+(int)Math.Ceiling(33*DeviceDpi/96d);
  if(y-size/2<clear && x-size/2<origin.X+80*DeviceDpi/96d){
   int mailTop=origin.Y+(int)Math.Round(padY+40*sy);
   if(mailTop-clear>=.80*size){
    size=Math.Min(size,mailTop-clear-1);
    y=clear+size/2;
   }else{
    // No gap between FPS and mail at small window sizes. Use the end of the HUD.
    x=origin.X+(int)Math.Round(padX+222*sx);
    y=origin.Y+(int)Math.Round(padY+29*sy);
   }
  }
  Bounds=new Rectangle(x-size/2,y-size/2,size,size);
  if(Region==null||buttonSize!=size){
   buttonSize=size;
   using var path=new System.Drawing.Drawing2D.GraphicsPath();
   path.AddEllipse(0,0,size,size);Region=new Region(path);
  }
 }
 int buttonSize;
 sealed class Medallion:Button {
  bool hover;
  protected override void OnMouseEnter(EventArgs e){base.OnMouseEnter(e);hover=true;Invalidate();}
  protected override void OnMouseLeave(EventArgs e){base.OnMouseLeave(e);hover=false;Invalidate();}
  protected override void OnPaint(PaintEventArgs e){
   var g=e.Graphics;g.SmoothingMode=System.Drawing.Drawing2D.SmoothingMode.AntiAlias;
   g.ScaleTransform(Width/44f,Height/44f);
   void Ring(float inset,string top,string bottom){
    var r=new RectangleF(inset,inset,44-inset*2,44-inset*2);
    using var b=new System.Drawing.Drawing2D.LinearGradientBrush(r,ColorTranslator.FromHtml(top),ColorTranslator.FromHtml(bottom),90f);
    g.FillEllipse(b,r);
   }
   Ring(0,"#0b0907","#060503");Ring(2,"#c3bb89","#605637");Ring(4,"#57513a","#25241e");
   Ring(6,"#171712","#aaa278");Ring(7.4f,hover?"#665232":"#403e36","#171714");
   using var glyph=new System.Drawing.Drawing2D.GraphicsPath();
   using var family=new FontFamily("Georgia");
   glyph.AddString("W",family,(int)FontStyle.Bold,21,PointF.Empty,StringFormat.GenericTypographic);
   var rect=glyph.GetBounds();
   using var shift=new System.Drawing.Drawing2D.Matrix();
   shift.Translate(22-rect.X-rect.Width/2,22.5f-rect.Y-rect.Height/2);glyph.Transform(shift);
   using var outline=new Pen(Color.FromArgb(28,19,7),2){LineJoin=System.Drawing.Drawing2D.LineJoin.Round};
   g.DrawPath(outline,glyph);
   using var gold=new System.Drawing.Drawing2D.LinearGradientBrush(glyph.GetBounds(),hover?Color.White:Color.FromArgb(255,236,176),Color.FromArgb(207,158,76),90f);
   g.FillPath(gold,glyph);
  }
 }
 FileSystemWatcher? links;
 string? previous,pending;
 bool ready;
 string? ReadRequest(){
  try{
   var path=Path.Combine(links!.Path,links.Filter);
   using var stream=new FileStream(path,FileMode.Open,FileAccess.Read,FileShare.ReadWrite|FileShare.Delete);
   if(stream.Length<44||stream.Length>16384)return null;
   byte[] data=new byte[stream.Length];stream.ReadExactly(data);
   if(data[^1]!=0||System.Buffers.Binary.BinaryPrimitives.ReadUInt32BigEndian(data.AsSpan(2))!=data.Length-6)return null;
   int idx=data.AsSpan().IndexOf("request"u8);
   if(idx<0||idx+10>=data.Length||data[idx+7]!=6)return null;
   idx+=8;int n=0;
   for(int k=0;k<3;k++){byte b=data[idx++];n=(n<<7)|(b&127);if(b<128)break;}
   if((n&1)==0||idx+(n>>1)!=data.Length-1)return null;
   return System.Text.Encoding.UTF8.GetString(data,idx,n>>1);
  }catch(IOException){return null;}catch(UnauthorizedAccessException){return null;}
 }

 bool inWorld;
 void StartPanel(string root){
  _=Handle;
  Watch(Path.Combine(root,"SharedObjects","game.aq.com"));
  WatchHud(Path.Combine(root,"SharedObjects","game.aq.com"));
  proc.BeginOutputReadLine();
  proc.EnableRaisingEvents=true;
 }
 void SetWorld(bool active){
  if(ending||IsDisposed||proc.HasExited||!IsWindow(game))return;
  inWorld=active;
  if(active)SyncButton();
  else if(Visible){CloseCharacter();if(opened)Toggle();Hide();}
 }
 static readonly Lazy<Dictionary<string,(string Page,string Title)>> quests=new(ReadQuests);
 static string Compact(string s){
  var result=new System.Text.StringBuilder();
  foreach(var c in s.Normalize(System.Text.NormalizationForm.FormD))
   if(char.IsLetterOrDigit(c))result.Append(char.ToLowerInvariant(c));
  return result.ToString();
 }
 static Dictionary<string,(string,string)> ReadQuests(){
  var index=new Dictionary<string,(string,string)>(StringComparer.OrdinalIgnoreCase);
  using var file=typeof(Wiki).Assembly.GetManifestResourceStream("aqw.quests")!;
  using var gz=new System.IO.Compression.GZipStream(file,System.IO.Compression.CompressionMode.Decompress);
  using var reader=new StreamReader(gz);
  string page="";
  while(reader.ReadLine() is string line){
   if(line.StartsWith('\t')){page=line[1..];continue;}
   if(page==""||line.Length==0)continue;
   AddTitle(index,page,line);
  }
  foreach(var entry in discoveries.Value)foreach(var t in entry.Value.Titles)AddTitle(index,entry.Key,t);
  return index;
 }
 static void AddTitle(Dictionary<string,(string,string)> index,string page,string line){
   var row=(page,line);
   index.TryAdd("="+line,row);
   var key=Compact(line);
   if(key.Length>0)index.TryAdd("~"+key,row);
   var cut=line.LastIndexOf(" (",StringComparison.Ordinal);
   if(cut>0&&line.EndsWith(')'))index.TryAdd(":"+Compact(line[..cut]),row);
 }

 sealed record Revision(DateTimeOffset Updated,string[] Titles);
 static string CacheFile=>Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"MugetsuWiki","quest-updates.json");
 static readonly Lazy<Dictionary<string,Revision>> discoveries=new(()=>{
  try{
   if(File.Exists(CacheFile)&&new FileInfo(CacheFile).Length<6_000_000){
    var data=JsonSerializer.Deserialize<Dictionary<string,Revision>>(File.ReadAllText(CacheFile));
    if(data!=null&&data.All(x=>ValidPage(x.Key)&&x.Value?.Titles!=null&&x.Value.Titles.All(t=>!string.IsNullOrWhiteSpace(t)&&t.Length<=350)))return data;
   }
  }catch(Exception){}
  return new();
 });
 static bool ValidPage(string page)=>page.Length<180&&Regex.IsMatch(page,@"^[a-z0-9-]+-quests?\z");
 static void SaveCache(){
  var path=CacheFile;
  string temp=path+"."+Environment.ProcessId+".tmp";
  try{
   Directory.CreateDirectory(Path.GetDirectoryName(path)!);
   File.WriteAllText(temp,JsonSerializer.Serialize(discoveries.Value));
   File.Move(temp,path,true);
  }catch(IOException){}catch(UnauthorizedAccessException){}
 }
 static IEnumerable<(string Page,DateTimeOffset Updated)> Recent(string xml){
  var doc=System.Xml.Linq.XDocument.Parse(xml);
  System.Xml.Linq.XNamespace ns="http://www.sitemaps.org/schemas/sitemap/0.9";
  const string origin="https://aqwwiki.wikidot.com/";
  foreach(var entry in doc.Root!.Elements(ns+"url")){
   string? link=entry.Element(ns+"loc")?.Value;
   if(link==null||!link.StartsWith(origin,StringComparison.Ordinal))continue;
   var page=link[origin.Length..];
   if(ValidPage(page)&&DateTimeOffset.TryParse(entry.Element(ns+"lastmod")?.Value,out var stamp)
     &&stamp>=new DateTimeOffset(2026,12,20,0,0,0,TimeSpan.Zero))yield return(page,stamp);
  }
 }
 static string[] Titles(string html){
  var result=new HashSet<string>();
  int start=html.IndexOf("id=\"page-content\"",StringComparison.Ordinal);
  if(start<0)return [];
  var limit=TimeSpan.FromMilliseconds(180);
  foreach(Match nav in Regex.Matches(html[start..],"<ul class=\"yui-nav\">(.*?)</ul>",RegexOptions.Singleline,limit))
   foreach(Match m in Regex.Matches(nav.Groups[1].Value,"<em>(.*?)</em>",RegexOptions.Singleline,limit)){
    var title=WebUtility.HtmlDecode(Regex.Replace(m.Groups[1].Value,"<[^>]+>","")).Trim();
    if(title.Length is >0 and <=350)result.Add(Regex.Replace(title,@"\s+"," "));
   }
  return result.ToArray();
 }
 CancellationTokenSource? lookup;
 string? missed;
 long retryAfter;
 void CancelLookup(){
  var active=lookup;lookup=null;active?.Cancel();
 }
 async Task<string> ResolveNew(string fallback,CancellationToken token){
  var title=Uri.UnescapeDataString(fallback.Split("#mugetsu=")[1]);
  if(missed==title&&Environment.TickCount64<retryAfter)return fallback;
  using var http=new HttpClient(new HttpClientHandler{AutomaticDecompression=DecompressionMethods.All,AllowAutoRedirect=false,UseCookies=false}){
   BaseAddress=new Uri("https://aqwwiki.wikidot.com/"),MaxResponseContentBufferSize=4_000_000};
  http.DefaultRequestHeaders.UserAgent.ParseAdd("MugetsuWikiIndex/1.0");
  var xml=await http.GetStringAsync("sitemap_page_1.xml",token);
  var cache=discoveries.Value;
  var candidates=Recent(xml).Where(x=>!cache.TryGetValue(x.Page,out var known)||known.Updated<x.Updated)
      .OrderByDescending(x=>x.Updated).Take(10).ToArray();
  bool changed=false;
  try{
   foreach(var (page,stamp) in candidates){
    token.ThrowIfCancellationRequested();
    using var reply=await http.GetAsync(page,token);
    if((int)reply.StatusCode==429)break;
    if(!reply.IsSuccessStatusCode)continue;
    var titles=Titles(await reply.Content.ReadAsStringAsync(token));
    token.ThrowIfCancellationRequested();
    if(titles.Length==0)continue;
    cache[page]=new(stamp,titles);changed=true;
    foreach(var t in titles)AddTitle(quests.Value,page,t);
    var found=QuestUrl(title);
    if(found.Contains("#mwquest="))return found;
   }
   missed=title;retryAfter=Environment.TickCount64+600000;
   return fallback;
  }finally{if(changed)SaveCache();}
 }
 async void OpenDestination(string url){
  CancelLookup();
  if(!url.StartsWith(StartPage+"search:main#mugetsu=",StringComparison.Ordinal)){Go(url);return;}
  using var active=new CancellationTokenSource(TimeSpan.FromSeconds(7));
  lookup=active;
  if(web!=null)web.Visible=false;
  status.Text="Procurando a missão nas atualizações da Wiki…";status.Visible=true;
  try{url=await ResolveNew(url,active.Token);}catch(Exception){}
  if(lookup!=active||ending||!opened||!ready)return;
  lookup=null;Go(url);
 }

 static string QuestUrl(string term){
  term=System.Net.WebUtility.HtmlDecode(term).Trim();
  var index=quests.Value;
  string key=Compact(term);
  if(index.TryGetValue("="+term,out var hit)||index.TryGetValue("~"+key,out hit)
    ||(key.Length>1&&index.TryGetValue(":"+key,out hit)))
   return "https://aqwwiki.wikidot.com/"+hit.Page+"#mwquest="+Uri.EscapeDataString(hit.Title);
  return StartPage+"search:main#mugetsu="+Uri.EscapeDataString(term);
 }
 const string QuestScript="""
 (()=>{
  if(location.hostname!=='aqwwiki.wikidot.com'||!location.hash.startsWith('#mwquest='))return;
  const norm=s=>s.normalize('NFKC').replace(/\s+/g,' ').trim().toLowerCase();
  let title=decodeURIComponent(location.hash.slice(9));
  const nav=[...document.querySelectorAll('#page-content .yui-nav > li > a')];
  const link=nav.find(a=>norm(a.textContent)===norm(title));
  if(!link){
   location.replace('https://aqwwiki.wikidot.com/search:main#mugetsu='+encodeURIComponent(title));
   return;
  }
  const set=link.closest('.yui-navset');
  const parents=[];
  for(let p=set.parentElement;p;p=p.parentElement){
   if(p.classList.contains('collapsible-block'))parents.push(p);
   if(p.parentElement?.classList.contains('yui-content'))parents.push(p);
  }
  for(const p of parents.reverse()){
   if(p.classList.contains('collapsible-block')){
    let toggle=p.querySelector(':scope > .collapsible-block-folded a');
    if(toggle?.offsetWidth)toggle.click();
   }else{
    let i=Array.from(p.parentElement.children).indexOf(p);
    p.parentElement.parentElement.querySelectorAll(':scope > .yui-nav > li > a')[i]?.click();
   }
  }
  link.click();
  const focus=()=>{
   if(!link.isConnected||!location.hash.startsWith('#mwquest=')||decodeURIComponent(location.hash.slice(9))!==title)return;
   let node=set.getBoundingClientRect().height>innerHeight&&set.querySelector('.yui-nav')?.offsetHeight>innerHeight*.55?link:set;
   node.scrollIntoView({block:'start',behavior:'instant'});
  };
  requestAnimationFrame(()=>requestAnimationFrame(focus));
  if(document.fonts)document.fonts.ready.then(focus);
 })()
 """;
 void FocusQuest(CoreWebView2 core){
  if(core.Source.Contains("#mwquest="))_ = core.ExecuteScriptAsync(QuestScript);
  else if(core.Source.Contains("/search:main#mugetsu="))_ = core.ExecuteScriptAsync(SearchScript);
 }
 void OpenWiki(Uri u){
  const string prefix="/search:site/a/p/q/";
  if(u.AbsolutePath.StartsWith(prefix,StringComparison.OrdinalIgnoreCase)){
   var term=Uri.UnescapeDataString((u.AbsolutePath[prefix.Length..]+u.Query+u.Fragment).Replace('+',' ')).Trim();
   if(term.Length>0){pending=QuestUrl(term);return;}
  }
  pending=u.AbsoluteUri;
 }
 const string SearchScript="""
 (()=>{
  if(location.hostname!=='aqwwiki.wikidot.com'||!location.hash.startsWith('#mugetsu='))return;
  const frame=document.querySelector('iframe[src^="/search:main/html/"]');
  if(!frame)return;
  const url=new URL(frame.src);
  url.hash='gsc.tab=0&gsc.q='+location.hash.slice(9)+'&gsc.sort=';
  frame.src=url.href;
  frame.style.cssText='width:100%;min-height:80vh;border:none';
 })()
 """;
 void Watch(string folder){
  Directory.CreateDirectory(folder);
  links=new FileSystemWatcher(folder,"MugetsuWikiLink.sol"){NotifyFilter=NotifyFilters.LastWrite|NotifyFilters.FileName|NotifyFilters.Size,SynchronizingObject=this};
  previous=ReadRequest();
  links.Changed+=OnLink;links.Created+=OnLink;links.EnableRaisingEvents=true;
 }
 async void OnLink(object? sender,FileSystemEventArgs args){
  for(int k=0;k<5;k++){
   if(ending||IsDisposed||proc.HasExited||links==null)return;
   string? request=ReadRequest();
   if(request==null){await Task.Delay(25);continue;}
   if(request==previous)return;
   previous=request;
   int split=request.IndexOf('|');
   if(split<1||!int.TryParse(request[..split],out _)||!Uri.TryCreate(request[(split+1)..],UriKind.Absolute,out var u)
     ||!IsWebLink(u))return;
   if(IsCharacter(u)){if(!inWorld||!Visible)SetWorld(true);OpenPage(u,true);return;}
   if(!IsWikiLink(u)){OpenPage(u,false);return;}
   if(!inWorld||!Visible)SetWorld(true);
   OpenWiki(u);
   if(!opened)Toggle();
   else if(ready){OpenDestination(pending!);pending=null;}
   else if(web==null)LoadWiki();
   return;
  }
 }

 bool opened,ending,wasMax;
 Rectangle original,docked;
 int width=490;
 protected override bool ShowWithoutActivation=>true;
 protected override CreateParams CreateParams {get{var p=base.CreateParams;p.ExStyle|=0x80;return p;}}
 [STAThread] static void Main(){
  Application.SetHighDpiMode(HighDpiMode.PerMonitorV2);
  Application.EnableVisualStyles();
  try{
   var file=GameFile;
   if(!File.Exists(file)){MessageBox.Show("Extraia a pasta completa do AQW2 antes de iniciar. Não encontrei Core\\AQW2Core.exe.","AQW2");return;}
   using var translator=SkillService.TryStart();
   var p=Process.Start(new ProcessStartInfo(file){UseShellExecute=false,RedirectStandardOutput=true,Environment={["RUST_LOG"]="warn,ruffle_desktop=info,ruffle_aqw_perf=info,ruffle_core=warn,ruffle_core::avm2=off,ruffle_core::stub=off,avm_trace=off"},WorkingDirectory=Path.GetDirectoryName(file)!})!;
   for(int i=0;i<300 && !p.HasExited && (p.MainWindowHandle==0||Area(p.MainWindowHandle).Width<250||p.MainWindowTitle.Length==0);i++){Thread.Sleep(80);p.Refresh();}
   if(p.HasExited||p.MainWindowHandle==0||Area(p.MainWindowHandle).Width<250)return;
   using var f=new Wiki(p);
   f.StartPanel(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"ruffle"));
   Application.Run();
  }catch(Exception ex){MessageBox.Show(ex.Message,"AQW2 • Wiki");}
 }
 Wiki(Process p){
  proc=p;game=p.MainWindowHandle;
  FormBorderStyle=FormBorderStyle.None;ShowInTaskbar=false;StartPosition=FormStartPosition.Manual;
  AutoScaleMode=AutoScaleMode.None;Text="AQW Wiki Enhanced";BackColor=Color.FromArgb(25,26,33);
  ForeColor=Color.WhiteSmoke;Font=new Font("Segoe UI",10);
  tools.Dock=DockStyle.Top;tools.Height=45;tools.Padding=new Padding(4,4,0,0);tools.WrapContents=false;
  status.Dock=DockStyle.Fill;status.TextAlign=ContentAlignment.MiddleCenter;status.Padding=new Padding(15);
  Controls.AddRange([status,tools,tab]);tab.Dock=DockStyle.Fill;
  StyleButton(tab,"W",26,"Abrir AQW Wiki Enhanced",Toggle);
  tab.Font=new Font("Georgia",12,FontStyle.Bold);tab.ForeColor=Color.FromArgb(249,206,125);
  tab.FlatAppearance.BorderSize=1;tab.FlatAppearance.BorderColor=Color.FromArgb(147,112,56);
  void Add(string text,int w,string tip,Action action){var b=new Button();StyleButton(b,text,w,tip,action);tools.Controls.Add(b);}
  Add("‹",32,"Voltar",()=>{if(lookup!=null){Go(ext+"src/popup/popup.html");return;}if(web?.CanGoBack==true)web.GoBack();});
  Add("›",32,"Avançar",()=>{if(web?.CanGoForward==true)web.GoForward();});
  Add("↻",34,"Recarregar",()=>{if(web?.CoreWebView2!=null)web.Reload();else LoadWiki();});
  Add("Enhanced",92,"Busca, inventário e ajustes",()=>Go(ext+"src/popup/popup.html"));
  tools.Controls[3].ForeColor=tab.ForeColor;
  Add("Wiki",52,"Página inicial",()=>Go(StartPage));
  Add("−",30,"Reduzir zoom",()=>Zoom(-.1));
  Add("+",30,"Aumentar zoom",()=>Zoom(.1));
  Add("↔",32,"Alternar largura",()=>{if(charSide!=null){charSide.Width=charSide.Width==490?740:490;return;}Restore();width=width==490?740:490;Fit();});
  Add("×",42,"Fechar Wiki",Toggle);
  tools.Visible=status.Visible=false;
  Follow();
  events=(_,ev,h,obj,child,_,_)=>{
   if(obj!=0||child!=0||ending||IsDisposed)return;
   if(ev==0x8003){
    if(!IsHandleCreated||h!=Handle||!inWorld||opened||charHost!=null)return;
   }else if(h!=game)return;
   if(ev==0x800B){
    if(inWorld&&!opened&&charHost==null&&(!Visible||!IsWindowVisible(Handle)))SyncButton();
    else Follow();
   }else if(IsHandleCreated){
    try{BeginInvoke(SyncButton);}catch(InvalidOperationException){}
   }
  };
  hideWatch=SetWinEventHook(0x8003,0x8003,0,events,(uint)Environment.ProcessId,0,0);
  focusWatch=SetWinEventHook(3,3,0,events,(uint)p.Id,0,0);
  restoreWatch=SetWinEventHook(0x17,0x17,0,events,(uint)p.Id,0,0);
  showWatch=SetWinEventHook(0x8002,0x8002,0,events,(uint)p.Id,0,0);
  watch=SetWinEventHook(0x800B,0x800B,0,events,(uint)p.Id,0,0);
  var context=new WindowsFormsSynchronizationContext(); proc.Exited+=(_,_)=>context.Post(_=>{ending=true;if(!IsDisposed&&IsHandleCreated)Close();Application.ExitThread();},null);
 }

 
 void StyleButton(Button b,string text,int w,string tip,Action action){
  b.Text=text;b.Width=w;b.Height=35;b.Margin=new Padding(1);b.FlatStyle=FlatStyle.Flat;
  b.BackColor=Color.FromArgb(38,40,49);b.FlatAppearance.BorderSize=0;b.FlatAppearance.MouseOverBackColor=Color.FromArgb(67,63,59);
  b.Cursor=Cursors.Hand;tips.SetToolTip(b,tip);b.Click+=(_,_)=>action();
 }
 void SyncButton(){
  if(ending||IsDisposed||!inWorld||opened||charHost!=null||!IsWindow(game)||IsIconic(game)||!IsWindowVisible(game))return;
  PlaceButton();
  if(!Visible)Show(new GameOwner(game));
  if(GetForegroundWindow()==game||!IsWindowVisible(Handle)){
   // Reassert the owned window without activating it or making it globally topmost.
   SetWindowPos(Handle,0,0,0,0,0,0x53);
  }
 }
 void Follow(){
  if(charHost!=null)return;
  if(!IsWindow(game)||IsIconic(game))return;
  var r=Area(game);if(r.Width<150||r.Height<100)return;
  if(!opened){PlaceButton();return;}
  if(r!=docked){
   if(r.Size!=docked.Size){original=docked=Rectangle.Empty;wasMax=false;Fit();return;}
   original.Offset(r.X-docked.X,r.Y-docked.Y);docked=r;
  }
  PositionPanel();
 }
 void PositionPanel(){
  var r=docked;var framed=(Style(game,-16)&0xc00000)!=0;
  int edge=framed?7:0;
  Bounds=new Rectangle(r.Right-edge,r.Top,width,r.Height-edge);
 }
 void Fit(){
  if(!IsWindow(game)||IsIconic(game))return;
  var screen=Screen.FromHandle(game);var framed=(Style(game,-16)&0xc00000)!=0;
  var space=framed?screen.WorkingArea:screen.Bounds;
  wasMax=framed&&IsZoomed(game);
  if(wasMax){ShowWindowAsync(game,9);System.Threading.Thread.Sleep(45);}
  original=Area(game);var r=wasMax?space:original;
  width=Math.Min(width,Math.Max(430,space.Width-460));
  r.Width=Math.Min(r.Width,space.Width-width);
  r.X=Math.Max(space.Left,Math.Min(r.X,space.Right-width-r.Width));
  docked=r;
  if(original!=r)MoveGame(game,r);
  docked=Area(game);PositionPanel();
 }
 void Restore(){
  if(original.IsEmpty||!IsWindow(game))return;
  if(Area(game)==docked && original!=docked)MoveGame(game,original);
  if(wasMax)ShowWindowAsync(game,3);
  original=docked=Rectangle.Empty;wasMax=false;
 }
 void Toggle(){
  opened=!opened;
  if(charSide!=null){
   charSide.Visible=tools.Visible=status.Visible=opened;
   if(opened)LoadWiki();
   else{pending=null;Unload();character?.Focus();}
   return;
  }
  tab.Visible=!opened;tools.Visible=status.Visible=opened;
  if(opened){Region=null;Fit();LoadWiki();}
  else{pending=null;Unload();Restore();Follow();if(inWorld)SetForegroundWindow(game);}
 }
 void Unload(){
  CancelLookup();ready=false;var old=web;web=null;
  if(old!=null){old.Parent?.Controls.Remove(old);old.Dispose();}
 }
 void Zoom(double d){if(web?.CoreWebView2!=null)web.ZoomFactor=Math.Clamp(web.ZoomFactor+d,.35,1.6);}
 bool Allowed(string url){
  if(ext!=""&&url.StartsWith(ext,StringComparison.OrdinalIgnoreCase))return true;
  if(!Uri.TryCreate(url,UriKind.Absolute,out var u))return false;
  return (u.Scheme=="https" || u.Scheme=="http"&&u.Host=="aqwwiki.wikidot.com") && u.Host is "aqwwiki.wikidot.com" or "account.aq.com" or "www.artix.com" or "www.aq.com" or "aq.com" or "github.com" or "ko-fi.com";
 }
 void Go(string url){CancelLookup();if(!Allowed(url)||web?.CoreWebView2 is not {} core)return;if(core.Source==url&&url.Contains("#mwquest=")){FocusQuest(core);return;}core.Navigate(url);}
 async void LoadWiki(){
  if(web!=null||!opened)return;
  status.Text="Carregando AQW Wiki Enhanced…";status.Visible=true;
  var v=new WebView2{Dock=DockStyle.Fill,DefaultBackgroundColor=BackColor,Visible=false};
  web=v;(charSide?.Controls??Controls).Add(v);v.BringToFront();
  try{
   string profile=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"MugetsuWiki","Perfil");
   
   var env=await CoreWebView2Environment.CreateAsync(null,profile,new CoreWebView2EnvironmentOptions{AreBrowserExtensionsEnabled=true});
   if(web!=v)return;
   await v.EnsureCoreWebView2Async(env);if(web!=v)return;
   var core=v.CoreWebView2;
   core.Settings.IsPasswordAutosaveEnabled=false;core.Settings.IsGeneralAutofillEnabled=false;
   core.Settings.AreDevToolsEnabled=false;core.Settings.IsWebMessageEnabled=false;
   core.IsMuted=true;
   core.DownloadStarting+=(_,e)=>e.Cancel=true;
   core.PermissionRequested+=(_,e)=>e.State=CoreWebView2PermissionState.Deny;
   core.NewWindowRequested+=(_,e)=>{
    e.Handled=true;if(!e.IsUserInitiated)return;
    if(Uri.TryCreate(e.Uri,UriKind.Absolute,out var uri)&&uri.Host is "www.google.com" or "cse.google.com" && uri.AbsolutePath=="/url"){
     var args=System.Web.HttpUtility.ParseQueryString(uri.Query);
     if(Uri.TryCreate(args["url"]??args["q"],UriKind.Absolute,out var dest)&&dest.Host=="aqwwiki.wikidot.com")Go(dest.AbsoluteUri);
    }else Go(e.Uri);
   };
   core.SourceChanged+=(_,e)=>{if(web==v&&!e.IsNewDocument)FocusQuest(core);};
   core.NavigationStarting+=(_,e)=>{if(!Allowed(e.Uri))e.Cancel=true;};
   var addon=await GetAddon(core.Profile);
   if(web!=v)return;
   ext="chrome-extension://"+addon.Id+"/";
   if(!addon.IsEnabled)await addon.EnableAsync(true);
   if(web!=v)return;
   core.NavigationCompleted+=(_,e)=>{
    if(web!=v||lookup!=null)return;
    if(!e.IsSuccess){if(e.WebErrorStatus!=CoreWebView2WebErrorStatus.OperationCanceled){status.Visible=true;status.Text="Falha ao carregar. Use ↻ para tentar novamente.\n"+e.WebErrorStatus;v.Visible=false;}return;}
    if(!Allowed(core.Source))return;
    status.Visible=false;v.Visible=true;
    FocusQuest(core);
    v.ZoomFactor=core.Source.StartsWith(ext+"src/popup/popup.html")?1:core.Source.StartsWith(ext)?.85:1;
   };
   ready=true;OpenDestination(pending??(ext+"src/popup/popup.html"));pending=null;
  }catch(Exception e){if(web==v){Unload();status.Visible=true;status.Text="Não foi possível abrir a Wiki.\n"+e.Message;}}
 }
 protected override void OnFormClosing(FormClosingEventArgs e){
  if(!ending&&IsWindow(game)&&e.CloseReason==CloseReason.UserClosing){e.Cancel=true;if(charHost!=null)CloseCharacter();else if(opened)Toggle();else SetForegroundWindow(game);return;}
  ending=true;character=null;hudEvents?.Dispose();hudEvents=null;links?.Dispose();links=null;UnhookWinEvent(watch);UnhookWinEvent(focusWatch);UnhookWinEvent(restoreWatch);UnhookWinEvent(showWatch);UnhookWinEvent(hideWatch);Unload();Restore();tips.Dispose();base.OnFormClosing(e);
 }
 protected override void OnFormClosed(FormClosedEventArgs e){base.OnFormClosed(e);Application.ExitThread();}
}

