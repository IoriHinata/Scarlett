package org.iori.scarlett

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.graphics.Canvas
import android.graphics.Color
import android.graphics.Paint
import android.graphics.RectF
import android.net.Uri
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.view.View
import android.widget.*
import java.io.BufferedReader
import java.io.InputStreamReader
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class MainActivity : Activity() {
 data class Node(val id:String,val label:String,val x:Float,val y:Float,var online:Boolean=true,var value:Double=0.0)
 private val nodes= mutableListOf(Node("RITEG","Энергия",.18f,.22f,value=92.0),Node("THERMAL","Термоконтроль",.50f,.16f,value=286.0),Node("NAV","Навигация",.82f,.22f,value=.9985),Node("ARCHIVES","Архивы",.18f,.48f,value=64.0),Node("ENGINES","Двигатели",.82f,.48f,value=0.0),Node("DAMPERS","Демпферы",.18f,.74f,value=98.0),Node("SAIL","Парус",.50f,.82f,value=87.0),Node("STRUCTURE","Корпус",.82f,.74f,value=100.0),Node("RADIATION","Радиация",.50f,.48f,value=.12),Node("DRONES","Дроны",.36f,.62f,value=4.0),Node("ASSEMBLY","Сборка ОСП",.64f,.62f,value=72.0),Node("SCARLETT_CORE","Ядро Scarlett",.50f,.34f,value=1.0))
 private val handler=Handler(Looper.getMainLooper());private var running=false;private var tick=0L;private var mode="STANDBY"
 private lateinit var terminal:TextView;private lateinit var scroll:ScrollView;private lateinit var map:ArkMap;private lateinit var status:TextView
 private val events= mutableListOf<String>();private val fmt=SimpleDateFormat("HH:mm:ss.SSS",Locale.getDefault())
 private val loop=object:Runnable{override fun run(){if(!running)return;tick++;val online=nodes.count{it.online};val energy=nodes.first{it.id=="RITEG"}.value;val temp=nodes.first{it.id=="THERMAL"}.value;val integrity=nodes.first{it.id=="STRUCTURE"}.value
 val load=online*3.7+(tick%17)*.13;val risk=(100-integrity).coerceAtLeast(0.0)+(temp-300).coerceAtLeast(0.0)*.15+(100-energy).coerceAtLeast(0.0)*.3
 log("CORE cycle=$tick | nodes=$online/"+nodes.size+" | load="+"%.2f".format(load)+"% | risk="+"%.2f".format(risk))
 nodes.filter{it.online}.forEach{log("BUS poll "+it.id+" → ACK value="+"%.3f".format(it.value))}
 if(energy<20)log("DECISION: reserve low; shed noncritical loads","WARN");if(temp>330||integrity<50||online<nodes.size)log("ALERT: degraded system; safe profile enabled","WARN")
 status.text="LIVE • $mode • TICK $tick • NODES $online/"+nodes.size;map.invalidate();drawTerminal();handler.postDelayed(this,1000)}}
 override fun onCreate(savedInstanceState:Bundle?){super.onCreate(savedInstanceState);build();log("BOOT: console initialized");drawTerminal()}
 override fun onDestroy(){running=false;handler.removeCallbacks(loop);super.onDestroy()}
 private fun build(){val root=LinearLayout(this).apply{orientation=LinearLayout.VERTICAL;setPadding(12,10,12,10);setBackgroundColor(Color.rgb(5,12,20))}
 root.addView(TextView(this).apply{text="SCARLETT // ARK CONTROL\nMISSION SYSTEM CONSOLE";textSize=18f;gravity=android.view.Gravity.CENTER;setTextColor(Color.rgb(80,230,190));setPadding(0,4,0,8)})
 status=TextView(this).apply{text="OFFLINE • STANDBY";textSize=12f;setTextColor(Color.rgb(255,190,70));setPadding(4,4,4,8)};root.addView(status)
 map=ArkMap();root.addView(map,LinearLayout.LayoutParams(-1,0,1.05f));root.addView(TextView(this).apply{text="ARK MAP • GREEN ONLINE / RED OFFLINE";textSize=11f;setTextColor(Color.rgb(120,210,220));gravity=android.view.Gravity.CENTER;setPadding(0,5,0,6)})
 val controls=GridLayout(this).apply{columnCount=2}
 button(controls,"▶ START LIVE"){if(!running){running=true;mode="AUTONOMOUS LIVE";log("OPERATOR: START REAL-TIME LOOP");handler.post(loop)}}
 button(controls,"■ STOP"){running=false;handler.removeCallbacks(loop);mode="PAUSED";log("OPERATOR: STOP loop");status.text="PAUSED"}
 button(controls,"NODE ON/OFF"){AlertDialog.Builder(this).setTitle("Select node").setItems(nodes.map{(if(it.online)"🟢 " else "🔴 ")+it.id+" — "+it.label}.toTypedArray()){_,i->val n=nodes[i];n.online=!n.online;log("OPERATOR: "+n.id+" → "+(if(n.online)"ONLINE" else "OFFLINE"),if(n.online)"INFO" else "CRIT");map.invalidate()}.show()}
 button(controls,"IMPORT TXT"){val i=Intent(Intent.ACTION_OPEN_DOCUMENT).apply{addCategory(Intent.CATEGORY_OPENABLE);type="text/plain"};startActivityForResult(i,TXT_REQUEST)}
 button(controls,"ANALYZE NOW"){analyze()}
 button(controls,"RESET"){running=false;handler.removeCallbacks(loop);tick=0;mode="STANDBY";nodes.forEach{it.online=true};log("RESET: all nodes restored; loop stopped");status.text="OFFLINE • STANDBY";map.invalidate()}
 root.addView(controls);root.addView(TextView(this).apply{text="TERMINAL / EVENT STREAM";textSize=12f;setTextColor(Color.rgb(80,230,190));setPadding(2,7,2,4)})
 terminal=TextView(this).apply{textSize=10.5f;setTextColor(Color.rgb(170,255,190));setPadding(6,5,6,5);typeface=android.graphics.Typeface.MONOSPACE};scroll=ScrollView(this).apply{addView(terminal)};root.addView(scroll,LinearLayout.LayoutParams(-1,0,.9f));setContentView(root)}
 private fun button(parent:GridLayout,label:String,action:()->Unit){val b=Button(this).apply{text=label;textSize=10f;setTextColor(Color.rgb(80,230,190));setBackgroundColor(Color.rgb(20,35,48));setOnClickListener{action()}};parent.addView(b,GridLayout.LayoutParams().apply{width=0;height=dp(46);columnSpec=GridLayout.spec(GridLayout.UNDEFINED,1f);setMargins(dp(2),dp(2),dp(2),dp(2))})}
 private fun dp(v:Int)=(v*resources.displayMetrics.density).toInt()
 private fun log(msg:String,level:String="INFO"){events.add("["+fmt.format(Date())+"] ["+level+"] "+msg);if(events.size>700)events.removeAt(0);if(::terminal.isInitialized)drawTerminal()}
 private fun drawTerminal(){terminal.text=events.takeLast(250).joinToString("\n");scroll.post{scroll.fullScroll(View.FOCUS_DOWN)}}
 private fun analyze(){val online=nodes.count{it.online};val energy=nodes.first{it.id=="RITEG"}.value;val temp=nodes.first{it.id=="THERMAL"}.value;log("ANALYTICS: online=$online/"+nodes.size+"; reserve="+"%.1f".format(energy)+"; temperature="+"%.1f".format(temp)+"K");val ok=online==nodes.size&&energy>20&&temp<330;log(if(ok)"ASSESSMENT: mission systems nominal" else "ASSESSMENT: degraded; contingency review required",if(ok)"INFO" else "WARN")}
 override fun onActivityResult(requestCode:Int,resultCode:Int,data:Intent?){super.onActivityResult(requestCode,resultCode,data);if(requestCode==TXT_REQUEST&&resultCode==RESULT_OK)data?.data?.let{importTxt(it)}}
 private fun importTxt(uri:Uri){try{contentResolver.openInputStream(uri)?.use{stream->BufferedReader(InputStreamReader(stream)).use{reader->var count=0;reader.forEachLine{raw->val line=raw.trim();if(line.isNotEmpty()&&!line.startsWith("#")){count++;processLine(line)}};log("TXT import complete: $count rows")}}}catch(e:Exception){log("TXT import error: "+e.message,"ERROR")}}
 private fun processLine(line:String){val p=line.split('|');if(p.size>=3){val id=p[1].trim().uppercase();val value=p[2].trim().toDoubleOrNull();val state=p.getOrNull(4)?.trim()?.uppercase();val n=nodes.firstOrNull{it.id==id||it.label.uppercase()==id}
 if(n!=null){if(value!=null)n.value=value;if(state=="OFFLINE"||state=="CRIT"){n.online=false;log("TXT→BUS "+n.id+" status="+state,"WARN")}else{n.online=true;log("TXT→BUS "+n.id+" updated value="+(value?: "n/a")+" status="+(state?: "OK"))}}
 else log("TXT telemetry sensor="+id+" value="+(value?:p[2])+" unit="+(p.getOrNull(3)?: "?")+" status="+(state?: "UNKNOWN"),if(state=="CRIT")"CRIT" else "INFO")}else log("TXT row skipped; expected timestamp|NODE_ID|VALUE|UNIT|STATUS","WARN");map.invalidate()}
 private inner class ArkMap:View(this@MainActivity){private val p=Paint(Paint.ANTI_ALIAS_FLAG)
 override fun onDraw(c:Canvas){super.onDraw(c);val w=width.toFloat();val h=height.toFloat();p.color=Color.rgb(12,24,36);c.drawRoundRect(RectF(2f,2f,w-2,h-2),dp(12).toFloat(),dp(12).toFloat(),p);p.color=Color.rgb(45,90,110);p.style=Paint.Style.STROKE;p.strokeWidth=dp(2).toFloat();c.drawRoundRect(RectF(w*.08f,h*.08f,w*.92f,h*.92f),dp(20).toFloat(),dp(20).toFloat(),p);p.style=Paint.Style.FILL
 nodes.forEach{n->val x=w*n.x;val y=h*n.y;p.color=Color.rgb(45,100,125);c.drawLine(w*.5f,h*.45f,x,y,p);p.color=if(n.online)Color.rgb(35,240,115)else Color.rgb(255,55,65);c.drawCircle(x,y,dp(7).toFloat(),p);p.color=Color.WHITE;p.textSize=dp(9).toFloat();p.textAlign=Paint.Align.CENTER;c.drawText(n.id,x,y+dp(19),p)}
 p.textAlign=Paint.Align.CENTER;p.color=Color.rgb(80,230,190);p.textSize=dp(11).toFloat();c.drawText("ARK / NODE NETWORK",w*.5f,dp(16).toFloat(),p)}}
 companion object{const val TXT_REQUEST=4107}
}
