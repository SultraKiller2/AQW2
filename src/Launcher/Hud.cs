sealed partial class Wiki {
 FileSystemWatcher? hudEvents;
 const string HudFile="MugetsuHud.sol";
 void WatchHud(string folder){
  hudEvents=new FileSystemWatcher(folder,HudFile){
   NotifyFilter=NotifyFilters.LastWrite|NotifyFilters.Size|NotifyFilters.FileName,
   SynchronizingObject=this
  };
  hudEvents.Created+=HudChanged;
  hudEvents.Changed+=HudChanged;
  hudEvents.Renamed+=HudChanged;
  hudEvents.EnableRaisingEvents=true;
  // Handle a HUD created before the host finished starting. Never replay a previous run.
  if(File.GetLastWriteTimeUtc(Path.Combine(folder,HudFile))>=proc.StartTime.ToUniversalTime())
   RefreshHud();
 }
 void HudChanged(object sender,FileSystemEventArgs e)=>RefreshHud();
 async void RefreshHud(){
  // Re-read the latest state on each event, including rapid leave/rejoin pairs.
  for(int attempt=0;attempt<4;attempt++){
   if(ending||IsDisposed||hudEvents==null||proc.HasExited)return;
   bool? active=ReadHud(Path.Combine(hudEvents.Path,HudFile));
   if(active.HasValue){
    if(active.Value!=inWorld)SetWorld(active.Value);
    else if(active.Value)SyncButton();
    return;
   }
   // A creation event can precede the end of the same write.
   if(attempt<3)await Task.Delay(12);
  }
 }
 static bool? ReadHud(string path){
  try{
   using var f=new FileStream(path,FileMode.Open,FileAccess.Read,FileShare.ReadWrite|FileShare.Delete);
   if(f.Length<40||f.Length>96)return null;
   Span<byte> data=stackalloc byte[(int)f.Length];
   f.ReadExactly(data);
   if(data[^1]!=0||System.Buffers.Binary.BinaryPrimitives.ReadUInt32BigEndian(data[2..])!=data.Length-6)return null;
   int i=data.IndexOf("state\u0006"u8);
   if(i<0||i+7>=data.Length)return null;
   var state=data[(i+7)..^1];
   if(data[i+6]!=state.Length*2+1)return null;
   if(state.SequenceEqual("off"u8))return false;
   if(state.StartsWith("on:"u8)&&System.Buffers.Text.Utf8Parser.TryParse(state[3..],out int _,out int count)&&count==state.Length-3)return true;
  }catch(IOException){}catch(UnauthorizedAccessException){}
  return null;
 }
}
