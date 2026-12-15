"""Generate KiCad 8-format editable prototype sheets, matching nets and parts lists.
Run only in a clean copy. This overwrites changes in generated files.
"""
from pathlib import Path
import csv, json, uuid, subprocess, xml.etree.ElementTree as ET
from collections import Counter
import re
root=Path(__file__).resolve().parent
def save(p,s):
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_text(s+'\n',encoding='utf-8')
def table(p,rows):
    with p.open('w',encoding='utf-8-sig',newline='') as f:csv.writer(f,delimiter=';').writerows(rows)
def q(s):return json.dumps(str(s),ensure_ascii=False)
def mm(x):return f'{float(x)*1.27:.4f}'
def xy(x,y):return mm(x)+' '+mm(y)
def fx(size=1.27,align='',hide=False):
    return f'(effects (font (size {size} {size})) '+(f'(justify {align})' if align else '')+(' hide' if hide else '')+')'
def prop(k,v,x,y,hide=False):
    return f'(property {q(k)} {q(v)} (at {xy(x,y)} 0) {fx(1.52,"",hide)})'
def line(*pts):
    return '(polyline (pts '+''.join(f'(xy {xy(x,y)})' for x,y in pts)+') (stroke (width 0.254) (type default)) (fill (type none)))'
def rect(x,y,u,v):
    return f'(rectangle (start {xy(x,y)}) (end {xy(u,v)}) (stroke (width 0.254) (type default)) (fill (type background)))'
symbols={}
def sym(name,prefix,g,pins,show=False,offset=4):
    # x, y (up), orientation, length, pin name, electrical type
    blocks=''
    for i,(x,y,a,l,n,t) in enumerate(pins,1):
        blocks+=f'(pin {t} line (at {xy(x,y)} {a}) (length {mm(l)}) (name {q(n)} {fx(1.35)}) (number "{i}" {fx(1.35)}))\n'
    s=f'''(symbol "{name}" {'' if show else '(pin_numbers hide)'} (pin_names (offset 0.76) {'' if show else 'hide'})
    (in_bom yes) (on_board yes)
    {prop("Reference",prefix,0,offset)}{prop("Value",name,0,-offset)}
    {prop("Footprint","",0,0,True)}{prop("Datasheet","",0,0,True)}
    (symbol "{name}_0_1" {g}) (symbol "{name}_1_1" {blocks}))'''
    symbols[name]=s,pins,prefix,offset
def two(name,prefix,g):
    sym(name,prefix,g,[(-5,0,0,3,'~','passive'),(5,0,180,3,'~','passive')],offset=3.5)
two('R','R',rect(-2,1,2,-1))
two('LDR','R',rect(-2,1,2,-1)+line((-2,3),(-1,1.5),(-1,2.2))+line((0,3),(1,1.5),(1,2.2)))
cap=line((-2,0),(-.5,0))+line((2,0),(.5,0))+line((-.5,-1.7),(-.5,1.7))+line((.5,-1.7),(.5,1.7))
two('C','C',cap)
two('CP','C',cap+line((-2.5,1.6),(-1.3,1.6))+line((-1.9,1),(-1.9,2.2)))
# Pin 1 is the cathode for diodes, as on common KiCad footprints.
for name in ['Diode','LED']:
    g=line((-1.5,1.4),(1.5,0),(-1.5,-1.4),(-1.5,1.4))+line((1.5,1.4),(1.5,-1.4))+line((-2,0),(2,0))
    if name=='LED':g+=line((0,1.5),(1,2.5),(.4,2.5))+line((1.5,1.5),(2.5,2.5),(1.9,2.5))
    sym(name,'D',g,[(5,0,180,3,'K','passive'),(-5,0,0,3,'A','passive')],offset=4)
two('Push','SW',line((-2,0),(1.8,1.4))+line((0,1),(0,2.2))+line((-1,2.2),(1,2.2)))
two('Fuse','F',rect(-2,1,2,-1)+line((-2,0),(2,0)))
sym('Pot','RV',rect(-2,1,2,-1)+line((-.6,-1.9),(0,-1),(.6,-1.9)),[(-5,0,0,3,'CCW','passive'),(0,-4,90,3,'W','passive'),(5,0,180,3,'CW','passive')],offset=3)
def head(name,typ,names):
    count=len(names)
    sym(name,'J',rect(-5,count*2,5,-count*2),[(9,(count-1)*2-i*4,180,4,n,t) for i,(n,t) in enumerate(zip(names,typ))],True,2*count+2.5)
head('Feed',['power_out']*2,['+5V','GND'])
head('Port',['passive']*2,['SIG','GND'])
head('Bus',['passive']*2,['+5V','GND'])
head('USB_GND',['passive'],['GND'])
head('C6_IO',['passive']*3,['IO18','IO0','GND'])
def dip(name,pintext):
    pinlist=pintext.split()
    n=len(pinlist)//2
    pins=[]
    for i,v in enumerate(pinlist):
        right=i>=n
        typ={'!':'power_in','>':'output','<':'input','=':'bidirectional',':':'passive'}[v[0]]
        pins.append((17 if right else -17,((i if right else 2*n-1-i)-n)*5-(n-1)*2.5,180 if right else 0,5,v[1:],typ))
    sym(name,'U',rect(-12,n*2.5+1,12,-n*2.5-1)+line((-2,n*2.5+1),(0,n*2.5-1),(2,n*2.5+1)),pins,True,n*2.5+4)
dip('TLC555CP','!GND <TRIG >OUT <RESET :CONT <THRES :DISCH !VDD')
dip('MCP6002','>OUT_A <IN_A- <IN_A+ !VSS <IN_B+ <IN_B- >OUT_B !VDD')
dip('MCP6004','>OUT_A <IN_A- <IN_A+ !VDD <IN_B+ <IN_B- >OUT_B >OUT_C <IN_C- <IN_C+ !VSS <IN_D+ <IN_D- >OUT_D')
dip('CD4013BE','>Q1 >/Q1 <CLK1 <RST1 <D1 <SET1 !VSS <SET2 <D2 <RST2 <CLK2 >/Q2 >Q2 !VDD')
dip('CD4053BE',':B1 :B0 :C1 :C :C0 <INH !VEE !VSS <SEL_C <SEL_B <SEL_A :A0 :A1 :A :B !VDD')
dip('CD4017BE','>Q5 >Q1 >Q0 >Q2 >Q6 >Q7 >Q3 !VSS >Q8 >Q4 >Q9 >CARRY <INHIBIT <CLOCK <RESET !VDD')
def uid(*s):return str(uuid.uuid5(uuid.NAMESPACE_URL,'chimera-b5/'+str(s)))
allparts=[]; index=[]; circuits=[]
class Sheet:
    def __init__(self,id,title,subtitle,groups,notes):
        self.id=id; self.d=root/'kicad'/id; self.d.mkdir(parents=True,exist_ok=True)
        self.title=title;self.subtitle=subtitle; self.items=[]; self.use=set();self.count=Counter()
        self.parts={};self.nets={};self.num=0;self.ports=[]
        self.page=uid(self.id,'page')
        self.text(12,14,'CHIMERA   /   B5     •     '+id[:2]+'     '+title,3.8)
        self.text(12,22,subtitle,1.85)
        self.text(314,14,'+5 V    /    R1',2.45,'right')
        self.text(314,22,'МАКЕТ     •     КОМПОНЕНТЫ THT',1.45,'right')
        for i,name in enumerate(groups):
            self.text(12+103*i,32,f'0{i+1}     {name}',2.05)
        for i,txt in enumerate(notes):self.text(12,181+5*i,txt,1.62)
        self.text(12,207,'СБОРКА    /    Один лист = одна макетка. Метки с одинаковым именем соединить проводом.',1.52)
        self.text(12,213,'DIP сверху, ключ вверху. У RV вывод 2 — движок. У CP плюс слева. У диодов катод справа.',1.52)
        self.text(12,219,'Все GND общие. VREF — локальная середина питания. Не подключать к шинам ±12 В.',1.52)
    def u(self):self.num+=1;return uid(self.id,self.num)
    def text(self,x,y,s,size=1.45,align='left'):
        self.items.append(f'(text {q(s)} (exclude_from_sim no) (at {xy(x,y)} 0) {fx(size,align)} (uuid {self.u()}))')
    def wire(self,x,y,u,v):
        self.items.append(f'(wire (pts (xy {xy(x,y)}) (xy {xy(u,v)})) (stroke (width 0) (type default)) (uuid {self.u()}))')
    def lab(self,x,y,name,side):
        if name=='-':
            self.items.append(f'(no_connect (at {xy(x,y)}) (uuid {self.u()}))');return
        angle=180 if side<0 else 0
        self.wire(x,y,x+side*5,y)
        self.items.append(f'(label {q(name)} (at {xy(x+side*5,y)} {angle}) {fx(1.52,"right bottom" if side<0 else "left bottom")} (uuid {self.u()}))')
    def place(self,x,y,name,value,nets,ref=None):
        s,pins,pr,h=symbols[name];self.use.add(name)
        if not ref:self.count[pr]+=1;ref=pr+str(self.count[pr])
        assert len(pins)==len(nets) and ref not in self.parts,(ref,nets,pins)
        self.parts[ref]=(name,value,nets)
        for i,net in enumerate(nets,1):
            if net!='-':self.nets[ref,str(i)]=net
        ps=''.join(f'(pin "{i+1}" (uuid {self.u()}))' for i in range(len(pins)))
        xval=x; yval=y+h
        if name=='Pot':xval=x+9;yval=y-3
        self.items.append(f'''(symbol (lib_id "Chimera:{name}") (at {xy(x,y)} 0) (unit 1)
        (in_bom yes) (on_board yes) (dnp no) (uuid {self.u()})
        {prop("Reference",ref,x,y-h)} {prop("Value",value,xval,yval)}
        {prop("Footprint","",x,y,True)} {prop("Datasheet","",x,y,True)} {ps}
        (instances (project "{self.id}" (path "/{self.page}" (reference "{ref}") (unit 1)))))''')
        return ref
    def chip(self,col,y,model,nets):
        x=58+103*col
        if len(symbols[model][1])%4==0:y+=0.5
        self.place(x,y,model,model+('-I/P' if model.startswith('MCP') else ''),nets.split())
        for pin,n in zip(symbols[model][1],nets.split()):self.lab(x+pin[0],y-pin[1],n,1 if pin[0]>0 else -1)
    def port(self,col,y,title,net,kind='Port',shift=0):
        x=40+103*col+shift
        ns=[net,'GND'] if kind!='C6_IO' else net.split()+['GND']
        ref=self.place(x,y,kind,title,ns)
        for pin,n in zip(symbols[kind][1],ns):self.lab(x+pin[0],y-pin[1],n,1)
        self.ports.append((ref,title,ns))
    def row(self,c,y,a,*args):
        # Alternating part definitions and net names. Direct wires join successive parts.
        n=len(args)//2;assert n*2==len(args)
        x=58+c*103-14*(n-1)
        last=a
        for i in range(n):
            part,net=args[2*i:2*i+2]
            kind,val=part.split('/',1)
            p=x+28*i
            ns=[last,net] if kind not in ('Diode','LED') else [net,last]
            self.place(p,y,kind,val,ns)
            if i==0:self.lab(p-5,y,last,-1)
            if i==n-1:self.lab(p+5,y,net,1)
            else:
                self.wire(p+5,y,p+23,y)
                self.items.append(f'(label {q(net)} (at {xy(p+5,y)} 0) {fx(1.24,"left bottom")} (uuid {self.u()}))')
            last=net
    def pot(self,c,y,a,w,b,val):
        x=58+c*103
        self.place(x,y,'Pot',val,[a,w,b])
        self.lab(x-5,y,a,-1);self.lab(x+5,y,b,1);self.lab(x,y+4,w,1)
    def pwr(self,n=1,mid=False):
        self.port(0,47,'POWER','+5V','Feed')
        for i in range(n):self.row(0,62+i*13,'+5V','C/100n','GND')
        yy=62+n*13
        self.row(0,yy,'+5V','CP/10u','GND')
        if mid:
            self.row(0,yy+14,'+5V','R/10k','VREF','R/10k','GND')
            self.row(0,yy+28,'VREF','CP/47u','GND')
    def finish(self):
        lib='\n'.join(symbols[k][0].replace(f'(symbol "{k}"',f'(symbol "Chimera:{k}"',1) for k in sorted(self.use))
        content=f'''(kicad_sch (version 20231120) (generator "eeschema") (uuid {self.page})
        (paper "A3") (title_block (title {q("CHIMERA   /   "+self.id)}) (rev "B5.1") (company "CHIMERA   •   5 V BENCH SERIES") (comment 1 "PROTOTYPE    /    NO PCB    /    LAB USE"))
        (lib_symbols {lib}) {''.join(self.items)}
        (sheet_instances (path "/" (page "1"))))'''
        save(self.d/(self.id+'.kicad_sch'),content)
        save(self.d/(self.id+'.kicad_pro'),json.dumps({'meta':{'filename':self.id+'.kicad_pro','version':1}},indent=2))
        save(self.d/'sym-lib-table','(sym_lib_table (version 7) (lib (name "Chimera")(type "KiCad")(uri "${KIPRJMOD}/../Chimera.kicad_sym")(options "")(descr "Bench 5V")))')
        rows=[]; connections=[]
        for ref,(kind,val,nets) in self.parts.items():
            rows.append([ref,kind,val]);allparts.append([self.id,ref,kind,val])
            for i,net in enumerate(nets):
                connections.append([ref,i+1,symbols[kind][1][i][4],net])
        table(self.d/'parts.csv',[['Ref','Symbol','Value']]+rows)
        table(self.d/'wiring.csv',[['Ref','Pin','Pin name','Net']]+connections)
        groups={}
        for (ref,p),net in self.nets.items():groups.setdefault(net,[]).append(ref+'.'+p)
        table(self.d/'nets.csv',[['Net','Join these pins']]+[[n,', '.join(a)] for n,a in groups.items()])
        circuits.append(self);index.append([self.id,self.title,self.subtitle,' | '.join(k+' '+t+' '+','.join(ns) for k,t,ns in self.ports)])


def new(id,title,subtitle,groups,*notes):
    s=Sheet(id,title,subtitle,groups,notes)
    global row,port,pot,chip
    row,port,pot,chip=s.row,s.port,s.pot,s.chip
    return s
s=new('01-POWER','POWER    /    Распределение питания','Внешний стабилизированный источник 5,0 В с ограничением тока. Все выходы соединены параллельно.',
['Вход и предохранитель','Индикация и фильтр','Четыре ответвления'],
'Проверь полярность и выстави ограничение тока на источнике до подключения макеток. F1 — плавкий предохранитель 250 мА.',
'Измерь 4,75…5,25 В на каждом выходе относительно общего провода. Суммарный ток всех ветвей контролируй по источнику.',
'Для большего числа плат повтори выходные разъёмы параллельно на защищённой шине. Контролируй общий ток.',
'Здесь нет защиты от переполюсовки. ESP32-C6 получает питание только от USB.')
port(0,51,'5V INPUT','VIN','Feed')
row(0,75,'VIN','Fuse/F250mA','+5V')
row(1,51,'+5V','CP/100u','GND')
row(1,72,'+5V','C/100n','GND')
row(1,93,'+5V','R/2.2k','LED_A','LED/RED','GND')
for i in range(4):port(2,50+28*i,'PWR '+str(i+1),'+5V','Bus')
s.finish()
for slow in [False,True]:
    s=new('04-LFO' if slow else '02-VCO','LFO    /    Тактовый генератор' if slow else 'VCO    /    Генератор звука',
    'Медленный прямоугольный сигнал для CLK, Gate и оптических модулей.' if slow else 'Прямоугольник с регулировкой частоты. Вход MOD меняет пороги таймера и скважность.',
    ['Питание и таймер','Времязадающая цепь','Вывод и модуляция'],
    'Установи RV1 в середину. C1 смонтируй у ножек 8 и 1. Для измерения периода используй щуп ×10 на RAW.',
    ('Без нагрузки ожидается примерно 0,15…2,9 Гц. LFO выдаёт только импульсы. Для плавной модуляции используй ADSR.' if slow else 'При свободном MOD расчётный диапазон около 64…584 Гц. На выводах 2 и 6 ожидается заряд и разряд между 1,67 и 3,33 В.'),
    ('Положительный фронт CLK переводит SEQ на следующий шаг. Не соединяй два выхода CLK между собой.' if slow else 'Ослабленный выход AUDIO подключи к LINE или MIX. PULSE — отдельный логический выход. MOD не калиброван в В/октаву.'),
    'RV1 включён реостатом. Соедини движок 2 с выводом 3. Одинаковые названия цепей действуют только на этом листе.')
    s.pwr()
    chip(0,117,'TLC555CP','GND TIME RAW +5V CTRL TIME DIS +5V')
    row(1,48,'+5V','R/4.7k','DIS')
    row(1,69,'DIS','R/'+('22k' if slow else '10k'),'RATE')
    pot(1,90,'RATE','TIME','TIME','B470k' if slow else 'B100k')
    row(1,114,'TIME','C/'+('10u film' if slow else '100n'),'GND')
    row(1,135,'CTRL','C/10n','GND')
    row(2,48,'RAW','R/1k','LOGIC')
    port(2,66,'CLK' if slow else 'PULSE','LOGIC')
    if not slow:
        row(2,85,'RAW','R/15k','AUDIO','R/10k','GND')
        port(2,103,'AUDIO','AUDIO')
        port(2,126,'MOD','MOD')
        row(2,144,'MOD','R/47k','CTRL')
    s.finish()

s=new('03-LINE','LINE    /    Выход на активную акустику','Простейший пассивный выход. Сигнал проходит через разделительный конденсатор, делитель и регулятор уровня.',
['Вход с макетки','Ослабление и громкость','Выход на AUX / LINE IN'],
'Питание не требуется. J2.1 — сигнал на один канал линейного входа. J2.2 — общий. Второй канал можно оставить свободным.',
'На входе активной колонки должно быть не менее 10 кОм. Установи минимум перед подключением. C1 — неполярный.',
'Низкоомные наушники и пассивный динамик требуют отдельного усилителя. Выход не рассчитан на такую нагрузку.',
'Контрольная точка VOL при минимуме должна быть близка к 0 В. При вращении RV1 громкость должна увеличиваться.')
port(0,51,'AUDIO IN','IN')
row(0,76,'IN','C/1u film','AC')
row(1,51,'AC','R/33k','TOP')
pot(1,80,'GND','VOL','TOP','A10k log')
row(2,51,'VOL','R/1k','LINE')
port(2,80,'LINE OUT','LINE')
s.finish()

def libwrite():
    save(root/'kicad/Chimera.kicad_sym','(kicad_symbol_lib (version 20231120) (generator "kicad_symbol_editor")\n'+'\n'.join(x[0] for x in symbols.values())+')')
libwrite()


s=new('05-CTRL','CTRL    /    Кнопка и ручной CV','Кнопка формирует Gate на время удержания. Отдельная ручка задаёт постоянное управляющее напряжение.',
['Питание','Кнопка без фиксации','Регулятор CV'],
'Кнопка SW1 замыкается при нажатии. У четырёхвыводной кнопки найди две разные группы контактов мультиметром.',
'На GATE ожидается около 0 В без нажатия и около 5 В при нажатии. Механический дребезг возможен.',
'CV меняется от 0 до 5 В без нагрузки. Под нагрузкой светодиода диапазон уменьшится. Для точных опытов добавь UTIL.',
'Проверяй Gate светодиодом только через резистор. Для тактирования SEQ предпочтителен CLK от LFO.')
s.pwr(0)
row(1,48,'+5V','Push/NO','KEY','R/1k','GATE')
row(1,69,'KEY','R/47k','GND')
port(1,91,'GATE','GATE')
pot(2,49,'GND','WIPER','+5V','B10k')
row(2,70,'WIPER','R/1k','CV')
port(2,91,'CV','CV')
s.finish()
s=new('06-MIX','MIX    /    Трёхканальный микшер','Инвертирующий сумматор с разделительными конденсаторами. Каналы работают только со звуковыми сигналами.',
['Питание и опорное напряжение','Три входа с регулировкой','Сумматор и выход'],
'RV1…RV3 регулируют уровень до разделительных конденсаторов. Для каждого входа усиление от движка около −0,32.',
'На SUM и MIX ожидается около 2,5 В по постоянному току. Выход B повторяет VREF и остаётся внутри модуля.',
'Подключи два VCO к разным входам и настрой близкие частоты. Соединять выходы генераторов напрямую нельзя.',
'Для работы с одним каналом выведи остальные уровни на минимум.')
s.pwr(1,True)
for i in range(3):
    y=44+45*i; a=str(i+1)
    port(1,y,'IN '+a,'IN'+a)
    pot(1,y+15,'GND','W'+a,'IN'+a,'B100k')
    row(1,y+30,'W'+a,'C/1u film','AC'+a,'R/47k','SUM')
chip(2,60,'MCP6002','MIX SUM VREF GND VREF BUF BUF +5V')
row(2,87,'MIX','R/15k','SUM')
row(2,106,'MIX','R/1k','OUT')
port(2,128,'AUDIO OUT','OUT')
s.finish()
for vcf in [False,True]:
    s=new('08-VCF' if vcf else '07-VCA','VCF    /    Оптический ФНЧ' if vcf else 'VCA    /    Оптический регулятор уровня',
    'Светодиод меняет сопротивление фоторезистора. Закрой пару от внешнего света непрозрачной трубкой.',
    ['Питание и буферы','Звуковой тракт','Оптическое управление'],
    'D1 и фоторезистор LDR расположи лицом друг к другу. Они связаны светом. Электрически их выводы не соединять.',
    'Выбирай красный LED высокой яркости и LDR с тёмным сопротивлением более 1 МОм. Дай паре время на реакцию.',
    ('При Rфото = 10 кОм оценка среза около 1,5 кГц. Уменьшая яркость, понижаешь срез. Здесь один полюс без резонанса.' if vcf else 'При Rфото = 10 кОм выходная амплитуда около половины входной. При затемнении возможна слышимая утечка.'),
    'Сначала подай 0 и 5 В с CTRL. Сравни INPUT и OUT. Движок RV1 меняет чувствительность, максимум при малом сопротивлении.')
    s.pwr(1,True)
    chip(0,136,'MCP6002','BUF BUF AC GND NODE AMP AMP +5V')
    port(1,46,'AUDIO IN','INPUT')
    row(1,63,'INPUT','C/1u film','AC','R/100k','VREF')
    row(1,82,'BUF','R/1k','LIM','LDR/GL5528','NODE')
    if vcf:
        row(1,100,'NODE','C/10n','GND')
        row(1,116,'NODE','R/1M','VREF')
    else:row(1,100,'NODE','R/10k','VREF')
    row(1,133,'AMP','R/1k','OUT')
    port(1,151,'AUDIO OUT','OUT')
    port(2,46,'CV 0-5V','CV')
    row(2,67,'CV','R/1k','LIMIT')
    pot(2,86,'LIMIT','LED_A','LED_A','B10k')
    row(2,108,'LED_A','LED/RED','GND')
    s.finish()

s=new('09-ADSR','ADSR    /    Генератор огибающей','CD4013 запоминает фазу атаки. CD4053 переключает три цепи заряда и разряда. MCP6002 буферизует выход и сравнивает уровни.',
['Питание и логика','Выбор ветви A, D или R','Времена и уровень'],
'Проверь PEAK ≈ 4 В и SUST от 0 до 3,44 В. При фронте GATE триггер выбирает A. При достижении PEAK выход RESET завершает A.',
'В удержании конденсатор стремится к SUST через D. При отпускании GATE ключ A подключает ветвь R к земле.',
'Защита от ложных запусков ограничена. Перед повторной атакой дай ENV опуститься ниже PEAK. Первую ноту начни с GATE = 0.',
'У RV1, RV2 и RV3 движок соединён с выводом 3. RV4 задаёт Sustain. C5 — плёночный, малой утечки.')
s.pwr(3)
chip(0,133,'CD4013BE','ATT - GATE RESET +5V GND GND GND GND GND GND - - +5V')
port(0,165,'GATE IN','GATE')
chip(1,64,'CD4053BE','A D - - - GND GND GND GND ATT GATE R AD ENV AD +5V')
row(1,96,'GATE','R/100k','GND')
chip(1,119,'MCP6002','BUF BUF ENV GND BUF PEAK RESET +5V')
row(1,142,'BUF','R/1k','OUT')
port(1,160,'ENV OUT','OUT')
for i,(a,b) in enumerate([('A','+5V'),('D','SUST'),('R','GND')]):
    y=44+27*i
    row(2,y,b,'R/4.7k',a+'_SET')
    pot(2,y+12,a+'_SET',a,a,'B470k')
row(2,125,'+5V','R/4.7k','STOP')
pot(2,138,'GND','SUST','STOP','B10k')
row(2,153,'+5V','R/10k','PEAK','R/39k','GND')
row(2,167,'ENV','C/1u film','GND')
s.finish()
s=new('10-UTIL','UTIL    /    Два буферных выхода','Повторитель A разгружает источник CV. Повторитель B передаёт сигнал с регулируемым ослаблением.',
['Питание и ОУ','Вход и коэффициент','Выходы CV'],
'Выход DIRECT следует за входом. SCALE даёт долю от 0 до 1. Вблизи шин выход MCP6002 может немного отличаться от входа.',
'Подай CV с CTRL, сравни два выхода без нагрузки и с подключённым VCA. Падение на резисторе 1 кОм возрастает под нагрузкой.',
'Этот прототип работает только с однополярными уровнями и не выполняет точного суммирования или инверсии.')
s.pwr()
chip(0,115,'MCP6002','BUF BUF IN GND SET BUF2 BUF2 +5V')
port(1,46,'CV IN','IN')
row(1,67,'IN','R/100k','GND')
pot(1,89,'GND','SET','BUF','B10k')
row(2,48,'BUF','R/1k','FULL')
port(2,69,'DIRECT','FULL')
row(2,98,'BUF2','R/1k','PART')
port(2,119,'SCALE','PART')
s.finish()
s=new('11-HOLD','S&H    /    Выборка и хранение','Пока высокий Gate открыт, конденсатор отслеживает вход. На спаде он запоминает последнее значение.',
['Питание и буферы','Ключ CD4053','Входы и выход'],
'У ключа A вывод 12 оставь свободным. При Gate = 1 контакты 13 и 14 связаны. При Gate = 0 вход HOLD изолирован.',
'Примени плёночный конденсатор с малой утечкой. Уровень дрейфует из-за утечек ключа, конденсатора и поверхности макетки.',
'Подай CV c CTRL. Удерживай кнопку, вращай ручку, отпусти кнопку и снова поверни ручку. Измерь OUT через 1 и 5 секунд.',
'Это режим track-and-hold. Для короткой выборки используй импульс длиной не менее нескольких миллисекунд.')
s.pwr(2)
chip(0,128,'MCP6002','BUF BUF IN GND HOLD DRIVE DRIVE +5V')
chip(1,68,'CD4053BE','- - - - - GND GND GND GND GND GATE - SOURCE HOLD - +5V')
row(1,105,'BUF','R/1k','SOURCE')
row(1,124,'HOLD','C/220n film','GND')
port(2,47,'CV IN','IN')
row(2,64,'IN','R/100k','GND')
port(2,86,'GATE IN','GATE')
row(2,104,'GATE','R/100k','GND')
row(2,125,'DRIVE','R/1k','OUT')
port(2,144,'CV OUT','OUT')
s.finish()


s=new('12-SEQ','SEQ    /    Четыре шага CV','После каждого нарастающего фронта CD4017 включает следующий потенциометр. Q4 возвращает счётчик на первый шаг.',
['Питание и счётчик','Четыре установки напряжения','Управление и буфер'],
'Тактовый вход подключи к CLK от LFO. Перед запуском нажми RESET. HIGH на Q0…Q3 по очереди питает соответствующий RV.',
'Диоды направлены катодом к общей точке BUS. Из-за прямого падения на диодах шкала начинается с мёртвой зоны.',
'Сначала настрой четыре разных напряжения и измерь OUT. Затем подключи OUT к MOD на VCO. Этот вход не имеет строя 1 В/октаву.',
'Для огибающей используй тот же CLK через разветвление. На этом листе отдельного выхода Gate нет.')
s.pwr(2)
chip(0,128,'CD4017BE','- S2 S1 S3 - - S4 GND - Q4 - - GND CLK RESET +5V')
for i in range(4):
    a=str(i+1);y=44+34*i
    pot(1,y,'GND','W'+a,'S'+a,'B47k')
    row(1,y+16,'W'+a,'Diode/1N4148','BUS')
port(2,46,'CLK IN','CLK')
row(2,62,'CLK','R/100k','GND')
row(2,75,'Q4','R/22k','RESET')
row(2,88,'+5V','Push/RESET','RESET')
row(2,101,'BUS','R/220k','GND')
chip(2,124,'MCP6002','BUF BUF BUS GND GND B B +5V')
row(2,146,'BUF','R/1k','OUT')
port(2,164,'CV OUT','OUT')
s.finish()
for fold in [False,True]:
    s=new('14-FOLD' if fold else '13-RING','FOLD    /    Сгиб волны' if fold else 'RING    /    Коммутационный модулятор',
    'Сигнал отражается вокруг уровня 2,5 В. Встроенный детектор знака управляет аналоговым ключом.' if fold else 'Прямоугольная несущая выбирает исходный или инвертированный сигнал. Обе ветви имеют одинаковое усиление по модулю.',
    ['Питание и середина','Вход и инвертор','Коммутатор и выход'],
    'На POS ожидается сигнал со смещением 2,5 В, на NEG — его зеркальная копия. R входа инвертора и R обратной связи равны.',
    ('Синус или треугольник дают яркий эффект. Симметричный прямоугольник после сгиба близок к постоянному уровню.' if fold else 'Подай на X звук, на Y логический PULSE второго VCO. Управляющий сигнал Y должен быть прямоугольным 0…5 В.'),
    ('Одна линия сгиба. Порог задаётся опорой. Задержка ОУ около перехода через опору может дать импульсы.' if fold else 'Здесь множитель ±1. В спектре возможны боковые полосы около нечётных гармоник несущей.'),
    'Для прослушивания подключи LINE с разделительным конденсатором. Эта цепь уберёт постоянное смещение.')
    s.pwr(2,True)
    chip(0,147,'MCP6004','POS POS AC +5V MID SUM NEG SEL MID POS GND VREF MID MID' if fold else 'POS POS AC +5V MID SUM NEG SPARE SPARE MID GND VREF MID MID')
    port(1,48,'X AUDIO','X')
    row(1,72,'X','C/1u film','AC','R/100k','MID')
    row(1,96,'POS','R/22k','SUM','R/22k','NEG')
    if not fold:
        port(1,120,'Y LOGIC','SEL')
        row(1,140,'SEL','R/100k','GND')
    chip(2,65,'CD4053BE','- - - - - GND GND GND GND GND SEL NEG POS RAW - +5V')
    row(2,105,'RAW','R/1k','OUT')
    port(2,129,'AUDIO OUT','OUT')
    s.finish()

s=new('15-NOISE','NOISE    /    Псевдослучайный шум','ESP32-C6-DevKitC-1 v1.2 с питанием от USB. Для этой функции с платы выводятся только GPIO18 и GND.',
['Контакты платы','Делитель','Выход'],
'J1.1 подключи к J3.10 платы Espressif, J1.2 к J3.1 платы. Внешняя шина +5 В сюда не подводится.',
'Прошей B5_C6.ino. При работе генератора GPIO18 переключается между 0 и 3,3 В. Оценка NOISE без нагрузки — 0…1,65 В.',
'Подключи NOISE к MIX или VCF. Для прослушивания используй LINE. Этот источник не калиброван по спектральной плотности.',
'Можно использовать ту же плату, что и на листе 16. На других моделях сначала сверь обозначения IO со схемой платы.')
port(0,52,'C6 IO18','IO18')
row(1,52,'IO18','R/10k','NOISE','R/10k','GND')
port(2,52,'NOISE OUT','NOISE')
s.finish()
s=new('16-SCOPE','SCOPE    /    Индикатор медленных сигналов','Делитель для GPIO0 на ESP32-C6-DevKitC-1 v1.2. Результат выводится в Serial Plotter на компьютере.',
['Вход 0…5 В','Входной делитель','Контакты платы'],
'Перед подключением платы подай стабильные 5 В на IN. На ADC проверь примерно 1,79 В. Выход за расчётные пределы недопустим.',
'J2.1 подключи к J1.7 платы Espressif, J2.2 к J1.15 платы. Объедини GND перед подачей сигнала. Питание платы только от USB.',
'Для B5_C6.ino используй Serial Plotter. Наблюдай Gate, LFO и ENV. Для звука VCO используй внешний осциллограф.',
'Только 0…5 В при включённой плате. Делитель не защищает от отрицательных напряжений, ±12 В и подачи сигнала на выключенную плату.')
port(0,52,'CV IN','IN')
row(1,52,'IN','R/10k','ADC','R/5.6k','GND')
row(1,77,'ADC','C/100n','GND')
port(2,52,'C6 IO0','ADC')
s.finish()
table(root/'parts-all.csv',[['Module','Ref','Symbol','Value']]+sorted(allparts))
table(root/'modules.csv',[['ID','Module','Description','Jacks']]+sorted(index))
def summary(filename,ids):
    counts=Counter((k,v if not k in ['Feed','Bus','Port','Push'] else k) for mod,r,k,v in allparts if int(mod[:2]) in ids)
    if 15 in ids or 16 in ids:counts['Board','ESP32-C6-DevKitC-1 v1.2 (shared)']+=1
    table(root/filename,[['Symbol','Part','Count']]+[[k,v,n] for (k,v),n in sorted(counts.items())])
summary('bom-first-tone.csv',[1,2,3])
summary('bom-voice.csv',list(range(1,11)))
summary('bom-all.csv',list(range(1,17)))


def validate():
    import tempfile
    folder=root/'pdf';folder.mkdir(exist_ok=True)
    records=[]
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp)
        for s in sorted(circuits,key=lambda s:s.id):
            file=s.d/(s.id+'.kicad_sch')
            def run(args):
                return subprocess.run(['kicad-cli','sch',*args,str(file)],check=True,capture_output=True,text=True)
            run(['erc','-o',str(tmp/'erc.txt')])
            report=(tmp/'erc.txt').read_text()
            if 'Errors 0  Warnings 0' not in report:print(s.id,report[:850],flush=True)
            run(['export','netlist','--format','kicadxml','-o',str(tmp/'net.xml')])
            nets=ET.parse(tmp/'net.xml').findall('.//nets/net')
            got={(n.attrib['ref'],n.attrib['pin']):net.attrib['name'].lstrip('/') for net in nets for n in net if not net.attrib['name'].startswith('unconnected-')}
            if got!=s.nets:print(s.id,'MISMATCH',set(s.nets.items())^set(got.items()),flush=True)
            run(['export','pdf','-o',str(folder/(s.id+'.pdf'))])
            records.append([s.id,len(s.parts),len(got),len(set(got.values())),str(got==s.nets),re.search('Errors .+?(?=\n)',report).group()])
    table(root/'checks.csv',[['Module','Parts','Connected pins','Nets','Pin match','KiCad ERC']]+records)
    print('Processed',len(records),'sheets.',flush=True)
    if any(x[4]!='True' or 'Errors 0  Warnings 0' not in x[5] for x in records):raise SystemExit(1)
if __name__=='__main__':validate()

