using System.Net;
using System.Net.Sockets;
using System.Text;
using System.Text.Json;
using System.Diagnostics;
using System.Security.Cryptography;

sealed class SkillService : IDisposable {
 readonly TcpListener socket=new(IPAddress.Loopback,0);
 readonly string path="/"+Convert.ToHexString(RandomNumberGenerator.GetBytes(20));
 readonly CancellationTokenSource stop=new();
 readonly SemaphoreSlim gate=new(1);
 readonly string folder;
 Process? worker;
 public static SkillService? TryStart(){
  try{return new SkillService(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"ruffle","SharedObjects","game.aq.com"));}
  catch(Exception){return null;}
 }
 SkillService(string root){
  folder=Path.Combine(Wiki.dir,"SkillLocal");
  socket.Start(12);
  string route=((IPEndPoint)socket.LocalEndpoint).Port+path;
  Directory.CreateDirectory(root);
  var dst=Path.Combine(root,"MuSkillRoute.sol");
  var tmp=dst+"."+Environment.ProcessId;
  var data=new List<byte>([0,191,0,0,0,0,84,67,83,79,0,4,0,0,0,0,0,12]);
  data.AddRange("MuSkillRoute"u8.ToArray());data.AddRange([0,0,0,3,11]);
  data.AddRange("route"u8.ToArray());data.Add(6);data.Add((byte)(route.Length*2+1));
  data.AddRange(Encoding.ASCII.GetBytes(route));data.Add(0);data[5]=(byte)(data.Count-6);
  File.WriteAllBytes(tmp,data.ToArray());File.Move(tmp,dst,true);
  _=Accept();
 }
 async Task Accept(){
  try{while(!stop.IsCancellationRequested){var conn=await socket.AcceptTcpClientAsync(stop.Token);_=Handle(conn);}}
  catch(OperationCanceledException){}catch(SocketException){}catch(ObjectDisposedException){}
 }
 async Task Handle(TcpClient conn){
  using(conn)try{
   using var limit=CancellationTokenSource.CreateLinkedTokenSource(stop.Token);
   limit.CancelAfter(25000);var ct=limit.Token;
   var stream=conn.GetStream();var buf=new byte[24576];int n=0,pos=-1;
   while(pos<0&&n<8192){
    int r=await stream.ReadAsync(buf.AsMemory(n),ct);if(r==0)return;n+=r;
    pos=buf.AsSpan(0,n).IndexOf("\r\n\r\n"u8);
   }
   if(pos<0)return;
   string[] head=Encoding.ASCII.GetString(buf,0,pos).Split("\r\n");
   if(head[0]!="POST "+path+" HTTP/1.1")return;
   var len=head.FirstOrDefault(x=>x.StartsWith("Content-Length:",StringComparison.OrdinalIgnoreCase));
   if(len==null||!int.TryParse(len[15..],out int size)||size<10||size>13000)return;
   pos+=4;
   if(pos+size>n)await stream.ReadExactlyAsync(buf.AsMemory(n,pos+size-n),ct);
   string src=Encoding.UTF8.GetString(buf,pos,size);
   if(!src.StartsWith("<b>")||!src.Contains("</b>"))return;
   string pt=await Translate(src,limit);
   byte[] json=JsonSerializer.SerializeToUtf8Bytes(new{src,pt});
   byte[] headers=Encoding.ASCII.GetBytes("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nConnection: close\r\nCache-Control: no-store\r\nContent-Length: "+json.Length+"\r\n\r\n");
   await stream.WriteAsync(headers,ct);await stream.WriteAsync(json,ct);
  }catch(Exception){}
 }
 void Kill(){
  var p=worker;worker=null;if(p==null)return;
  try{if(!p.HasExited){p.Kill();p.WaitForExit(1000);}}catch(Exception){}p.Dispose();
 }
 void ReleaseIdle(){if(!gate.Wait(0))return;try{Kill();}finally{gate.Release();}}
 async Task<string> Translate(string src,CancellationTokenSource limit){
  var ct=limit.Token;
  await gate.WaitAsync(ct);
  try{
    var info=new ProcessStartInfo(Path.Combine(folder,"engine","python.exe"),"-B -u -X utf8 local.py"){
     WorkingDirectory=folder,UseShellExecute=false,CreateNoWindow=true,RedirectStandardInput=true,RedirectStandardOutput=true,
     StandardOutputEncoding=new UTF8Encoding(false),StandardInputEncoding=new UTF8Encoding(false)
    };
    worker=Process.Start(info)!;
   await worker.StandardInput.WriteLineAsync(JsonSerializer.Serialize(src));
   string? line;
   var elapsed=Stopwatch.StartNew();
   while(true){
    line=await worker.StandardOutput.ReadLineAsync(ct);
    if(line=="@model-start"){limit.CancelAfter(TimeSpan.FromMinutes(15));continue;}
    if(line=="@model-end"){limit.CancelAfter(25000);continue;}
    break;
   }
   // Never release a delayed outgoing chat message after a long first download.
   if(elapsed.Elapsed.TotalSeconds>25 && src.StartsWith("<b>MuChat1</b>",StringComparison.Ordinal)){
    using var payload=JsonDocument.Parse(src.Substring("<b>MuChat1</b>".Length));
    var direction=payload.RootElement.GetProperty("dir").GetString();
    if(direction is "en" or "es")throw new TimeoutException();
   }
   return JsonSerializer.Deserialize<string>(line!)??throw new IOException();
  }finally{
   Kill();
   gate.Release();
  }
 }
 public void Dispose(){stop.Cancel();socket.Stop();ReleaseIdle();}
}
