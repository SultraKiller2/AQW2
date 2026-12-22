import flash.display.*;
import flash.text.*;
import flash.events.*;
import flash.net.*;
import flash.geom.Point;
class ChatUI {
 var down=false;var ui:Dynamic;var m:Dynamic;var nc:Dynamic;var lines:MovieClip;var input:TextField;var send:Dynamic;
 var cfg:SharedObject;var opts:Dynamic;
 var button=new Sprite();var menu=new Sprite();var banner=new Sprite();
 var ticket=0;var pending="";var preview="";var dest="";var version=0;var passing=false;
 var queue:Array<Dynamic>=[];var busy=false;var active=false;
 var stageRef:Stage;
 static function main(){try{new ChatUI(flash.Lib.current.parent.parent);}catch(_:Dynamic){}}
 function new(root:Dynamic){
  ui=root;stageRef=ui.stage;m=ui.mcInterface;nc=ui.nc;
  if(m==null||nc==null||m.ncText==null||m.ncSendText==null||nc.ncTextLine==null||m.getChildByName("translator")!=null)return;
  input=m.ncText;send=m.ncSendText;lines=nc.ncTextLine;
  if(input.width<60)return;
  cfg=SharedObject.getLocal("MuChatOptions","/");opts=cfg.data;
  if(!Reflect.hasField(opts,"enabled"))opts.enabled=false;
  if(!Reflect.hasField(opts,"incoming")){
   opts.incoming="pt";opts.transmit=true;opts.confirm=false;
   for(k in ["receive","original","zone","party","guild","whisper"])Reflect.deleteField(opts,k);
   try{cfg.flush();}catch(_:Dynamic){}
  }
  if(opts.lang!="es")opts.lang="en";
  button.name="translator";button.buttonMode=true;button.mouseChildren=false;
  button.x=(m.bsend!=null&&m.bsend.x>input.x+40?m.bsend.x-3:input.x+input.width)-9;button.y=input.y+input.height/2;
  fit();
  input.addEventListener("focusIn",function(e:Event){haxe.Timer.delay(fit,1);});
  input.addEventListener("change",function(e:Event){fit();},false,-10);
  m.addChild(button);
  menu.name="translatorSettings";banner.name="translatorPreview";
  for(panel in [menu,banner]){panel.visible=false;ui.addChild(panel);}
  banner.mouseEnabled=false;banner.mouseChildren=false;
  button.addEventListener("click",function(e:MouseEvent){e.stopPropagation();menu.visible=false;opts.enabled=!opts.enabled;apply();});
  button.addEventListener("rightClick",function(e:MouseEvent){e.stopPropagation();settings();});
  ui.addEventListener("removedFromStage",removed);
  apply(false);
 }
 function fit(){
  var room=button.x-10-input.x;
  if(room>20&&input.width>room)input.width=room;
 }
 function removed(e:Event){
  if(e.target!=ui)return;
  stageRef.removeEventListener("keyUp",release);down=false;version++;queue=[];reset();menu.visible=false;

 }
 function clear(s:Sprite){s.graphics.clear();while(s.numChildren>0)s.removeChildAt(0);}
 function label(s:Sprite,t:String,x:Float,y:Float,color:Int,size:Int=9):TextField{
  var f=new TextField();f.defaultTextFormat=new TextFormat("Arial",size,color,true);
  f.autoSize=LEFT;f.selectable=false;f.mouseEnabled=false;f.text=t;f.x=x;f.y=y;s.addChild(f);return f;
 }
 function box(s:Sprite,w:Float,h:Float){
  var g=s.graphics;g.lineStyle(1,0xB8A269);g.beginFill(0x131315,.98);g.drawRoundRect(0,0,w,h,8,8);g.endFill();
 }
 function anchor():Point{return ui.globalToLocal(button.localToGlobal(new Point()));}
 function show(s:Sprite,t:String){
  clear(s);var p=anchor();var f=label(s,t,6,3,0xFFFFFF);
  if(f.width>238){f.multiline=true;f.wordWrap=true;f.width=238;}
  box(s,f.width+12,f.height+6);s.x=Math.max(3,p.x-s.width+14);s.y=p.y-s.height-15;s.visible=true;
 }
 function settings(){
  menu.visible=!menu.visible;if(!menu.visible)return;
  var p=anchor();menu.x=Math.max(3,p.x-137);menu.y=p.y-120;
  drawMenu();
 }
 function drawMenu(){
  clear(menu);box(menu,149,104);label(menu,"Tradutor do chat",5,2,0xFFDE82,10);
  var close=new Sprite();box(close,13,13);label(close,"X",1,-1,0xFFAA88);close.x=132;close.y=3;menu.addChild(close);
  close.buttonMode=true;close.addEventListener("click",function(e:MouseEvent){e.stopPropagation();menu.visible=false;});
  var keys=["enabled","incoming","transmit","lang","confirm"];
  var titles=["Tradutor","Receber em","Traduzir envio","Enviar em","Confirmar envio"];
  for(i in 0...keys.length){
   var k=keys[i];var row=new Sprite();row.name=k;menu.addChild(row);row.y=19+16*i;row.buttonMode=true;
   row.graphics.beginFill(i%2==0?0x242426:0x19191C);row.graphics.drawRect(3,0,143,16);row.graphics.endFill();
   label(row,titles[i],5,0,0xEEEEEE);
   var val:Dynamic=Reflect.field(opts,k);
   var lang=k=="lang"||k=="incoming";
   var title=lang?(val=="en"?"Inglês":val=="pt"?"PT-BR":"Espanhol"):(val?"Sim":"Não");
   label(row,title,95,0,lang?0xFFE08A:val?0x8DE273:0xAAAAAA);
   row.addEventListener("click",function(e:MouseEvent){
    e.stopPropagation();
    if(k=="lang")opts.lang=opts.lang=="en"?"es":"en";
    else if(k=="incoming")opts.incoming=opts.incoming=="pt"?"es":"pt";
    else Reflect.setField(opts,k,!Reflect.field(opts,k));
    apply();drawMenu();
   });
  }
 }
 function apply(save=true){
  if(save)try{cfg.flush();}catch(_:Dynamic){}
  active=opts.enabled;version++;reset();queue=[];
  clear(button);var g=button.graphics;var col=active?0xFFD86D:0xB7B7AF;
  g.lineStyle(1.4,col);g.beginFill(0x171717);g.drawCircle(0,0,8);g.endFill();
  label(button,"A",-7,-8,col,10);g.lineStyle(.8,col);g.moveTo(3,-2);g.lineTo(3,0);g.moveTo(.5,0);g.lineTo(6,0);g.moveTo(1.5,0);g.lineTo(3,3);g.lineTo(5.5,5);g.moveTo(5,0);g.lineTo(3,3);g.lineTo(.5,5);
  var controls:Array<Dynamic>=[input,send];for(obj in controls){var ev=obj==input?"keyDown":"click";obj.removeEventListener(ev,submit);if(active&&opts.transmit)obj.addEventListener(ev,submit,false,1500);}
  input.removeEventListener("change",edited);
  stageRef.removeEventListener("keyUp",release);down=false;
  if(active&&opts.transmit){input.addEventListener("change",edited);}
  lines.removeEventListener("added",added);
  if(active)lines.addEventListener("added",added);

 }
 function release(e:KeyboardEvent){if(e.keyCode==13){down=false;stageRef.removeEventListener("keyUp",release);}}
 function edited(e:Event){reset();}
 function reset(){ticket++;pending=preview=dest="";banner.visible=false;}
 function game():Dynamic{
  var n:Dynamic=ui;
  for(i in 0...6){
   if(n==null)break;
   if(Std.isOfType(n,MovieClip)&&n.chatF!=null)return n;
   n=n.parent;
  }
  return null;
 }
 function channelAllowed(c:String):Bool{return c=="zone"||c=="party"||c=="guild"||c=="whisper";}
 function target():String{
  var root:Dynamic=game();
  if(root!=null){
   var chat:Dynamic=root.chatF;
   if(chat.chn!=null&&chat.chn.cur!=null){
    // AQW shares typ="message" across zone, party, guild and trade.
    var channel:String=chat.chn.cur.str;
    if(channel!=null&&channel!=""){
     if(!channelAllowed(channel))return "";
     return channel+":"+(channel=="whisper"?Std.string(chat.pmNm):"");
    }
   }
  }
  if(m.ncPrefix==null)return "";
  var prefix:String=m.ncPrefix.text;
  var typ=StringTools.startsWith(prefix,"To ")?"whisper":prefix.split(":")[0].toLowerCase();
  if(typ=="chat"||typ=="")typ="zone";
  return channelAllowed(typ)?typ+":"+prefix:"";
 }
 function safe(t:String):Bool{return t.length>0&&t.length<=400&&!~/^\s*[\/!#@%]|https?:|www\.|[\r\n<>]|\w+\.\w{2,}\//i.match(t);}
 function submit(e:Event){
  if(passing||!active)return;
  if(e.type=="keyDown"){
   var k=cast(e,KeyboardEvent);if(k.keyCode==27){reset();return;}if(k.keyCode!=13)return;
  }
  var src=input.text;if(!~/[a-zA-ZÀ-ÿ]{2}/.match(src)||~/^(gg|lol|ok|ty|tysm|np|afk|brb|gl|glhf|ggwp|xd|kk+|haha+|LoO|AP|CAv|LR|SC|VHL|DPS|taunt|healer)[.!?]*$/i.match(src)||!safe(src)||StringTools.trim(src)=="")return;
  var channel=target();if(channel==""){reset();return;}
  e.stopImmediatePropagation();e.preventDefault();
  if(e.type=="keyDown"){
   if(down)return;down=true;stageRef.addEventListener("keyUp",release);
  }
  if(pending==src&&dest==channel){
   if(preview!="")deliver();return;
  }
  reset();pending=src;dest=channel;var stamp=ticket;

  request(opts.lang,[src],function(arr:Array<String>){
   if(stamp!=ticket||pending!=src||dest!=channel)return;
   if(input.text!=src||target()!=channel||ui.stage==null){reset();return;}
   var text=arr==null?"":arr[0];
   if(text==null||!safe(text)||text.length>(input.maxChars>0?input.maxChars:120)){
    reset();show(banner,"Falha na tradução. Texto mantido.");var id=ticket;
    haxe.Timer.delay(function(){if(ticket==id)banner.visible=false;},2200);return;
   }
   preview=text;
   if(opts.confirm&&text!=src)show(banner,"Enter • "+text);else deliver();
  });
 }
 function deliver(){
  if(ui.stage==null||input.text!=pending||dest!=target()||preview==""){reset();return;}
  var text=preview;reset();input.text=text;passing=true;
  try{send.dispatchEvent(new MouseEvent("click",true));}catch(_:Dynamic){}
  passing=false;
 }
 function request(lang:String,texts:Array<String>,done:Array<String>->Void){
  var loader=new URLLoader();var sent=false;
  function finish(a:Array<String>){if(!sent){sent=true;done(a);}}
  function fail(e:Event){finish(null);}
  try{
   var route:String=SharedObject.getLocal("MuSkillRoute","/").data.route;
   if(route==null||!~/^[0-9]+\/[0-9A-Fa-f]{40}$/.match(route)){finish(null);return;}
   var req=new URLRequest("http://127.0.0.1:"+route);req.method=URLRequestMethod.POST;req.contentType="text/plain";
   req.data="<b>MuChat1</b>"+haxe.Json.stringify({dir:lang,lines:texts});
   loader.addEventListener("ioError",fail);loader.addEventListener("securityError",fail);
   loader.addEventListener("complete",function(e:Event){
    try{
     var data:Dynamic=haxe.Json.parse(loader.data);var a:Array<String>=haxe.Json.parse(data.pt);
     finish(data.src==req.data&&a.length==texts.length?a:null);
    }catch(_:Dynamic){finish(null);}
   });
   loader.load(req);
  }catch(_:Dynamic){finish(null);}
 }
 function added(e:Event){
  try{
   var clip:Dynamic=e.target;
   if(clip.parent!=lines||!Std.isOfType(clip,MovieClip)||clip.numChildren!=1||clip.muChecked==true||clip.hasURL==true)return;
   clip.muChecked=true;
   var f:TextField=Std.downcast(clip.getChildAt(0),TextField);if(f==null)return;
   if(StringTools.startsWith(f.text,"To "))return;
   var re=~/^(?:\[(Party|Guild|Whisper)\] |From )?([a-zA-Z0-9_\- ]{1,32}): (.+)$/i;
   if(!re.match(f.text)||re.matched(2).toUpperCase()=="SERVER")return;
   var channel=StringTools.startsWith(f.text,"From ")?"whisper":re.matched(1)==null?"zone":re.matched(1).toLowerCase();
   var root:Dynamic=game();
   if(root!=null&&root.sfc!=null&&root.sfc.myUserName!=null&&StringTools.trim(re.matched(2)).toLowerCase()==Std.string(root.sfc.myUserName).toLowerCase())return;
   var src=re.matched(3);
   if(~/^(gg|lol|ok|ty|np|afk|brb|gl|ggwp|xd|kk+|haha+|LoO|AP|CAv|LR|SC|VHL|DPS|taunt|healer)[.!?]*$/i.match(src))return;
   if(!channelAllowed(channel)||!safe(src)||!~/[a-zA-Z]{2}/.match(src))return;
   if(queue.length>=16)queue.shift();
   queue.push({f:f,clip:clip,src:src,original:f.text});
   pump();
  }catch(_:Dynamic){}
 }
 function pump(){
  if(busy||queue.length==0)return;
  busy=true;var batch=queue.splice(0,8);var stamp=version;
  request(opts.incoming=="es"?"in_es":"pt",[for(it in batch)it.src],function(result:Array<String>){
   busy=false;
   if(result!=null&&version==stamp&&ui.stage!=null)for(i in 0...batch.length)try{replaceLine(batch[i],result[i]);}catch(_:Dynamic){}
   pump();
  });
 }
 function replaceLine(it:Dynamic,text:String){
  var f:TextField=it.f;var clip:Dynamic=it.clip;var src:String=it.src;
  if(clip.parent!=lines||clip.hasURL==true||f.text!=it.original||text==null||text==src||!safe(text))return;
  var pos=f.length-src.length;var fmt=f.getTextFormat(pos,pos+1);
  var old=f.height;var prefix=f.getTextFormat(0,1);
  var runs=[];var from=0;
  for(i in 1...pos)if(f.getTextFormat(i,i+1).color!=prefix.color){runs.push({a:from,b:i,fmt:prefix});prefix=f.getTextFormat(i,i+1);from=i;}
  runs.push({a:from,b:pos,fmt:prefix});
  f.text=f.text.substr(0,pos)+text;
  for(r in runs)f.setTextFormat(r.fmt,r.a,r.b);
  f.setTextFormat(fmt,pos,f.length);
  var diff=f.height-old;
  if(diff!=0){
   for(i in 0...lines.numChildren){var child=lines.getChildAt(i);if(child.y>clip.y)child.y+=diff;}
   lines.y-=diff;
  }
 }
}
