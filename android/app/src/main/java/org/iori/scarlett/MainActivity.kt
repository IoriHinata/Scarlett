package org.iori.scarlett

import android.app.Activity
import android.os.Bundle
import android.graphics.Color
import android.view.Gravity
import android.widget.*
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

class MainActivity : Activity() {
    private val nodes = linkedMapOf(
        "Node_RITEG" to "Энергосеть РИТЭГа", "Node_Thermal" to "Термоконтроль", "Node_Navigation" to "Навигация",
        "Node_Archives" to "Архивные капсулы", "Node_Engines" to "Двигательные камеры", "Node_Dampers" to "Магнитные демпферы",
        "Node_Sail" to "Солнечный парус", "Node_Structure" to "Структура корпуса", "Node_Radiation" to "Радиационный мониторинг",
        "Node_Drones" to "Дроны-фабрики", "Node_Assembly" to "Сборка ОСП", "Node_ScarlettCore" to "Ядро Скарлетт")
    private val disabled = mutableSetOf<String>()
    private val journal = mutableListOf<String>()
    private lateinit var logView: TextView
    private lateinit var nodeView: TextView
    private var awake = false
    private var mode = "Пассивный полёт"
    override fun onCreate(savedInstanceState: Bundle?) { super.onCreate(savedInstanceState); render() }
    private fun render() {
        val root = LinearLayout(this).apply { orientation=LinearLayout.VERTICAL; setPadding(20,18,20,16); setBackgroundColor(Color.rgb(10,18,30)) }
        root.addView(TextView(this).apply { text="SCARLETT // ПАРАДОКС\nСИМУЛЯТОР НЕЙРОЯДРА"; textSize=21f; setTextColor(Color.rgb(110,220,255)); gravity=Gravity.CENTER; setPadding(0,0,0,16) })
        root.addView(TextView(this).apply { text="РЕЖИМ: $mode"; textSize=15f; setTextColor(Color.WHITE) })
        nodeView=TextView(this).apply { setTextColor(Color.LTGRAY); textSize=13f; setPadding(0,12,0,12); text=nodes.entries.joinToString("\n") { (id,label)->"${if(id in disabled) "[OFF]" else "[OK]"} $label" } }
        val scroll=ScrollView(this); scroll.addView(nodeView); root.addView(scroll,LinearLayout.LayoutParams(-1,0,1f))
        val actions=LinearLayout(this).apply { orientation=LinearLayout.VERTICAL }
        addButton(actions,"Инициировать пробуждение") { if(!awake){ awake=true; mode="Пробуждение"; log("Тройной триггер подтверждён: свет / тепло / гравитация. Фильтр 24 часа."); log("Минимальное ядро запущено. Диагностика: Где я? Что происходит?") } else log("Ядро уже пробуждено.","WARN"); refresh() }
        addButton(actions,"Запросить анализ") { mode="Анализ"; log("Анализ завершён. Оценка временного коэффициента dτ/dt: 0.9985 (демонстрационная)."); log("Гипотеза по объекту: требуется сверка со звездным каталогом (офлайн).","WARN"); refresh() }
        addButton(actions,"Отключить / восстановить узел") { val names=nodes.values.toTypedArray(); AlertDialogBuilder().show(names) { index -> val id=nodes.keys.elementAt(index); if(id in disabled){disabled.remove(id);log("Узел $id восстановлен.")}else{disabled.add(id);log("Потеря узла $id. Запущен contingency-план.","CRIT");mode="Contingency"};refresh() } }
        addButton(actions,"Ввод телеметрии") { telemetryDialog() }
        addButton(actions,"Сброс миссии") { disabled.clear(); journal.clear(); awake=false; mode="Пассивный полёт"; refresh() }
        root.addView(actions)
        root.addView(TextView(this).apply { text="ЖУРНАЛ"; setTextColor(Color.rgb(110,220,255)); textSize=15f; setPadding(0,12,0,4) })
        logView=TextView(this).apply { setTextColor(Color.WHITE); textSize=12f; setPadding(6,4,6,4) }
        val logScroll=ScrollView(this); logScroll.addView(logView); root.addView(logScroll,LinearLayout.LayoutParams(-1,0,1f)); refresh()
        setContentView(root)
    }
    private fun addButton(parent:LinearLayout,label:String,action:()->Unit){ parent.addView(Button(this).apply { text=label; setOnClickListener{action()} }) }
    private fun log(message:String,level:String="INFO"){ val time=SimpleDateFormat("yyyy-MM-dd HH:mm:ss",Locale.getDefault()).format(Date()); journal.add("[$time] $level: $message") }
    private fun refresh(){ if(::logView.isInitialized) logView.text=journal.joinToString("\n"); if(::nodeView.isInitialized) nodeView.text=nodes.entries.joinToString("\n"){(id,label)->"${if(id in disabled) "[OFF]" else "[OK]"} $label"} }
    private fun telemetryDialog(){ val input=EditText(this).apply{hint="TIMESTAMP|SENSOR_ID|VALUE|UNIT|STATUS";setText("349:05:13:00:00|THERM_NOSE|480|K|WARN") }; android.app.AlertDialog.Builder(this).setTitle("Ручная телеметрия").setView(input).setPositiveButton("Обработать"){_,_-> val p=input.text.toString().split('|'); if(p.size==5){val status=p[4].trim().uppercase(); log("$status: ${p[1]}=${p[2]} ${p[3]} (${p[0]})",status); if(status=="CRIT"){mode="Contingency";log("Запущен contingency-план безопасного режима.","WARN")}}else log("Ошибка формата телеметрии. Ожидается 5 полей.","WARN");refresh() }.setNegativeButton("Отмена",null).show() }
    private inner class AlertDialogBuilder { fun show(items:Array<String>, callback:(Int)->Unit){ android.app.AlertDialog.Builder(this@MainActivity).setTitle("Выберите узел").setItems(items){_,which->callback(which)}.setNegativeButton("Отмена",null).show() } }
}
