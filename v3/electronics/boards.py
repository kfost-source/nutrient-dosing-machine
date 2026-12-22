"""The circuits of Version 3's own boards as data. make_boards.py draws them for KiCad, check_boards.py tests them, cost_boards.py adds up the parts.
Net names: +24V_F1 is the 24 V branch behind fuse F1 and so on, as in diagrams/netlist.py. GND is the common 0 V. Names ending in _ISO are on the isolated side."""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kicad_writer import Board
R0,R12='Resistor_SMD:R_0603_1608Metric','Resistor_SMD:R_1206_3216Metric'
CF={'0603':'Capacitor_SMD:C_0603_1608Metric','0805':'Capacitor_SMD:C_0805_2012Metric','1206':'Capacitor_SMD:C_1206_3216Metric','1210':'Capacitor_SMD:C_1210_3225Metric'}
class B(Board):
    def R(s,v,a,b,mpn='',fp=R0,note=''): return s.add('R','Device:R',v,{'1':a,'2':b},mpn or f'any, {v} 1% '+fp.split('R_')[1][:4],fp,note,True)
    def C(s,v,a,b='GND',size='0603',note=''): return s.add('C','Device:C',v,{'1':a,'2':b},f'any, {v} X7R {size}',CF[size],note,True)
    def CE(s,v,a,mpn,fp='Capacitor_SMD:CP_Elec_10x10.5',b='GND'): return s.add('C','Device:C_Polarized',v,{'1':a,'2':b},mpn,fp,'',True)
    def D(s,v,k,a,fp='Diode_SMD:D_SMA',sym='Device:D',note=''): return s.add('D',sym,v,{'K':k,'A':a},v,fp,note,True)
    def TVS(s,v,k,a='GND',fp='Diode_SMD:D_SMC'): return s.add('D','Device:D_TVS',v,{'1':k,'2':a},v,fp,'surge clamp, both ways',True) if v.endswith('CA') else s.D(v,k,a,fp,'Device:D_Zener','surge clamp')
    def L(s,v,a,b,mpn,fp): return s.add('L','Device:L',v,{'1':a,'2':b},mpn,fp,'',True)
    def LED(s,c,k,a): return s.add('D','Device:LED',c,{'K':k,'A':a},f'any, {c} LED 0603','LED_SMD:LED_0603_1608Metric','',True)
    def PF(s,v,a,b,mpn): return s.add('F','Device:Polyfuse',v,{'1':a,'2':b},mpn,'Fuse:Fuse_1812_4532Metric','resets by itself',True)
    def Q(s,v,g,d,so,sym=None): return s.add('Q',('ndm3:' if v in('BSS138','2N7002','BSS84') else 'Transistor_FET:')+(sym or v),v,{'G':g,'D':d,'S':so},v,'Package_TO_SOT_SMD:SOT-23')
    def JMP(s,v,a,b): return s.add('JP','Jumper:SolderJumper_2_Open',v,{'1':a,'2':b},'copper only','Jumper:SolderJumper-2_P1.3mm_Open_RoundedPad1.0x1.5mm','',True)
    def J(s,name,nets,kind='MC'):
        n=len(nets); oc={2:1844210,3:1844223,4:1844236,5:1844249,6:1844252,7:1844265,8:1844278,9:1844281,10:1844294,11:1844304,12:1844317,13:1844320,14:1844333,15:1844346,16:1844359}
        m,f={'MC':(f'Phoenix MC 1,5/{n}-G-3,5 ({oc.get(n)})',f'Connector_Phoenix_MC:PhoenixContact_MC_1,5_{n}-G-3.5_1x{n:02d}_P3.50mm_Horizontal'),'HDR':(f'any, 1x{n} pin header 1.27 mm',f'Connector_PinHeader_1.27mm:PinHeader_1x{n:02d}_P1.27mm_Vertical'),'GH':(f'JST BM{n:02d}B-GHS-TBT',f'Connector_JST:JST_GH_BM{n:02d}B-GHS-TBT_1x{n:02d}-1MP_P1.25mm_Vertical'),'LUG':('M4 screw and lug on a plated hole','MountingHole:MountingHole_4.3mm_M4_Pad_Via')}[kind]
        return s.add('J',f'Connector_Generic:Conn_01x{n:02d}',name,{str(i+1):v for i,v in enumerate(nets)},m,f)
    def flag(s,*nets):
        for v in nets: s.add('#FLG','power:PWR_FLAG','power comes in here',{'1':v})
    # ---- circuits used on several boards
    def buck(s,title,vin,out,rtop,rbot,rc,cc,l,lm,dm,cout,k,note=''):
        s.block(title,note or 'Rated for 60 V, so a converter that runs wild does not reach the processor.'); a=f'{k}_'
        s.add('U','Regulator_Switching:TPS54360DDA','TPS54360B',{'VIN':vin,'EN':'NC','GND':'GND','GNDPAD':'GND','BOOT':a+'BOOT','SW':a+'SW','FB':a+'FB','COMP':a+'COMP','RT/CLK':a+'RT'},'TI TPS54360BDDAR','Package_SO:TI_SO-PowerPAD-8_ThermalVias')
        s.C('4.7uF 50V',vin,size='1210'); s.C('4.7uF 50V',vin,size='1210'); s.C('100nF 50V',vin); s.C('100nF 50V',a+'BOOT',a+'SW'); s.D(dm,a+'SW','GND','Diode_SMD:D_SMC','Device:D_Schottky'); s.L(l,a+'SW',out,lm,'Inductor_SMD:L_APV_APH1040')
        for _ in range(cout): s.C('22uF 16V',out,size='1210')
        s.R(rtop,out,a+'FB'); s.R(rbot,a+'FB','GND'); s.R('243k',a+'RT','GND',note='400 kHz'); s.R(rc,a+'COMP',a+'CZ'); s.C(cc,a+'CZ'); s.C('47pF',a+'COMP')
    def buck33(s,vin,out='+3V3',k='BK3'): s.buck('24 V to 3.3 V',vin,out,'31.6k','10k','6.19k','22nF','15uH','APV APH1040-150 or like, 15 uH 4 A','B360',2,k)
    def ldo(s,vin,out,v,note=''): s.block(f'{v} V supply',note or 'Stands 40 V all the time and 60 V for a moment.'); s.add('U','Regulator_Linear:LM2936-'+v,'LM2936-'+v,{'VI':vin,'GND':'GND','VO':out},f'TI LM2936MP-{v}','Package_TO_SOT_SMD:SOT-223-3_TabPin2'); s.C('100nF 50V',vin); s.C('47uF 10V',out,size='1210'); s.C('100nF',out)
    def rs485(s,title,tx,rx,de,a,b,v='+3V3',term=True,note=''):
        s.block(title,note); s.add('U','ndm3:THVD1450D','THVD1450',{'DI':tx,'RO':rx,'DE':de,'~{RE}':de,'VCC':v,'GND':'GND','A':a,'B':b},'TI THVD1450DR','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm'); s.add('D','Diode:SM712_SOT23','SM712',{'1':a,'2':b,'3':'GND'},'Semtech SM712.TCT','Package_TO_SOT_SMD:SOT-23')
        s.C('100nF',v); s.R('10k',de,'GND',note='listens after a reset'); s.R('10k',rx,v)
        if term: s.R('120',a,a+'_T',fp=R12); s.JMP('end of line',a+'_T',b)
    def iso485(s,title,tx,rx,de,a,b,vin,note=''):
        """a probe line with no metal path to the rest: light couplers for the signals, a small converter for the supply. Returns its ground and its 12 V"""
        g,v3,v12,x=a[:-2]+'_GND_ISO',a[:-2]+'_3V3_ISO','+12V_'+a[:-2]+'_ISO',a[:-2]+'I_'
        s.block(title,(note+'\n' if note else '')+'Probes stand in the same liquid, so their line and supply have no metal path to the rest. 9,600 baud.')
        s.add('U','Isolator:TLP293-4','TLP293-4',{'1':x+'L1','2':tx,'16':x+'DI','15':g,'3':x+'L2','4':'GND','14':v3,'13':x+'DE','5':x+'L3','6':x+'RO','12':rx,'11':'GND','7':v3,'8':v3,'10':'GND','9':'GND'},'Toshiba TLP293-4(GB)','Package_SO:SOIC-16_4.55x10.3mm_P1.27mm')
        s.add('U','ndm3:THVD1450D','THVD1450',{'DI':x+'DI','RO':x+'RO','DE':x+'DE','~{RE}':x+'DE','VCC':v3,'GND':g,'A':a,'B':b},'TI THVD1450DR','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm'); s.add('D','Diode:SM712_SOT23','SM712',{'1':a,'2':b,'3':g},'Semtech SM712.TCT','Package_TO_SOT_SMD:SOT-23')
        s.R('560','+3V3',x+'L1'); s.R('560',de,x+'L2'); s.R('560',v3,x+'L3'); s.R('2.2k',x+'DI',v3); s.R('2.2k',x+'DE',g,note='listens after a reset'); s.R('10k',x+'RO',v3); s.R('2.2k',rx,'+3V3'); s.R('120',a,a+'_T',fp=R12); s.JMP('end of line',a+'_T',b); s.R('680',a,v3); s.R('680',b,g); s.C('100nF',v3,g)
        s.block('Isolated 12 V and 3.3 V for '+title.split(':')[0],'Each pH probe takes 6 mA at 24 V by its page.'); s.add('PS','Converter_DCDC:TBA2-2412','B2412S-2WR3',{'+Vin':vin,'-Vin':'GND','+Vout':v12,'-Vout':g},'Mornsun B2412S-2WR3 or Traco TBA 2-2412','Converter_DCDC:Converter_DCDC_TRACO_TBA2-xxxx_Single_THT'); s.add('U','Regulator_Linear:LM2936-3.3','LM2936-3.3',{'VI':v12,'GND':g,'VO':v3},'TI LM2936MP-3.3','Package_TO_SOT_SMD:SOT-223-3_TabPin2')
        s.C('4.7uF 50V',vin,size='1210'); s.C('10uF 25V',v12,g,'1210'); s.C('100nF 50V',v12,g); s.C('47uF 10V',v3,g,'1210')
        return g,v12
    def c031(s,nets,v='+3V3',c011=False):
        S='MCU_ST_STM32C0:STM32C011F_4-6_Px' if c011 else 'MCU_ST_STM32C0:STM32C031C_4-6_Tx'; from kicad_writer import symbol,pins
        P={p['name'] for p in pins(symbol(*S.split(':')))}; n={k:'NC' for k in P}; n.update({'VDD':v,'VSS':'GND','PA13':'SWDIO','PF2':'NRST'}); n['PA14']='SWCLK'
        if not c011: n['VREF+']=v
        n.update(nets); s.add('U',S,'STM32C011F6P6' if c011 else 'STM32C031C6T6',n,'ST STM32C011F6P6' if c011 else 'ST STM32C031C6T6','Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm' if c011 else 'Package_QFP:LQFP-48_7x7mm_P0.5mm')
        s.J('programming',[v,'SWDIO','GND','SWCLK','NRST'],'HDR'); s.C('100nF',v); s.C('4.7uF',v,size='0805'); s.C('100nF','NRST'); s.R('10k','NRST',v)
    def loop(s,title,exc,adc,j,tag,v='+3V3'): s.block(title,'Two contacts with 47k across them. Dry 2.7 V, wet below 1.7 V, cut wire 3.3 V, shorted 0 V.\nPowered only while it is read, so the contacts do not wear away.'); s.J(j,[tag,'GND']); s.R('10k',exc,tag); s.R('10k',tag,adc); s.C('100nF',adc); s.D('BAT54S','GND','GND') if 0 else s.add('D','Diode:BAT54S','BAT54S',{'1':'GND','2':v,'3':adc},'any, BAT54S','Package_TO_SOT_SMD:SOT-23')
    def sense(s,v,net,rt='100k',rb='8.2k'): s.R(rt,v,net); s.R(rb,net,'GND'); s.C('100nF',net)
    def coil(s,drv,out,sup): s.Q('BSS138',drv,out,'GND'); s.D('S1M',sup,out)
def G(n,c=1): return ['GND']*c
# ================================================================ SP-1: input guard
def sp1():
    b=B('SP-1_input_guard','SP-1 Input guard board'); b.intro='Used in the prototype and in production. Sits between breaker CB-1 and converter PS-02.\nCuts the machine off when the battery is reversed, below 20 V, above 32 V or above 25 A.\nIt stands 50 V and more without passing it on.'
    b.sheet('1_guard','Input guard'); b.block('Guard','UV 19.8 V falling, 20.8 V rising. OV 31.8 V. Current limit 50 mV / 2 mohm = 25 A.\nAfter a short it stays off until the main switch is turned off and on, because a person should look first.')
    b.add('U','ndm3:LTC4368','LTC4368-2',{'VIN':'VIN','UV':'UV','OV':'OV','~{SHDN}':'SHDN','RETRY':'GND','~{FAULT}':'FAULT','GATE':'GATE','SENSE':'VSNS','VOUT':'VGUARD','GND':'GND'},'Analog Devices LTC4368IMS-2#PBF','Package_SO:MSOP-10_3x3mm_P0.5mm')
    for d,so in(('VIN','SRC'),('VSNS','SRC')): b.add('Q','Transistor_FET:Q_NMOS_GDS','CSD19536KTT',{'G':'GATE','D':d,'S':so},'TI CSD19536KTT, 100 V, 2 mohm','Package_TO_SOT_SMD:TO-263-2')
    b.R('1.62M','VIN','UV'); b.R('15.8k','UV','OV'); b.R('26.1k','OV','GND'); b.R('510k','VIN','SHDN'); b.R('22k','GATE','GCAP'); b.C('33nF 100V','GCAP',size='0805'); b.R('0.002 3W','VSNS','VGUARD','any, 2 mohm 1% 3 W 2512','Resistor_SMD:R_2512_6332Metric')
    b.TVS('SMCJ51CA','VIN'); b.C('1uF 100V','VIN',size='1206'); b.C('1uF 100V','VIN',size='1206'); b.C('10nF','OV')
    b.block('Output','The coil keeps the converter\'s switching noise out of the battery cable.'); b.L('4.7uH 24A','VGUARD','+VIN_PS02','Vishay IHLP6767GZER4R7M01','Inductor_SMD:L_Vishay_IHLP-6767'); b.C('1uF 100V','VGUARD',size='1206'); b.CE('470uF 63V','VGUARD','Panasonic EEV-FK1J471M','Capacitor_SMD:CP_Elec_18x17.5'); b.CE('470uF 63V','+VIN_PS02','Panasonic EEV-FK1J471M','Capacitor_SMD:CP_Elec_18x17.5')
    b.R('10k','VGUARD','LG'); b.LED('green','GND','LG'); b.D('1N4148W','LR0','VIN','Diode_SMD:D_SOD-123'); b.R('22k','LR0','LR'); b.LED('red','FAULT','LR'); b.R('10k','VGUARD','VBAT_SENSE',note='so a short on this wire does nothing')
    b.block('Cables'); b.J('from CB-1, +',['VIN'],'LUG'); b.J('from battery, 0 V',['GND'],'LUG'); b.J('to PS-02, +',['+VIN_PS02'],'LUG'); b.J('to PS-02, 0 V',['GND'],'LUG'); b.J('battery voltage to U5',['VBAT_SENSE','GND']); b.flag('VIN','GND')
    return b
# ================================================================ SB-1: pump and light board
PUMPS=[('DP-A','+24V_F7',1.2),('DP-B','+24V_F7',1.2),('DP-C','+24V_F7',1.2),('DP-E','+24V_F7',.7),('DP-U','+24V_K3_BASE',.4),('DP-F','+24V_K3_FINE',.4),('DP-D','+24V_K3_ACID',.7)]
def sb1():
    b=B('SB-1_pump_board','SB-1 Pump and light board'); b.intro='Used in the prototype and in production, in dry box DB-01 between the pump motors.\nTakes orders over data line B1. Turns the seven dosing pumps, sets the speed of P-01 and P-02, and lights the filler lights.\nBy its wiring only one dosing pump can turn at a time, and pumps A to E stop after about 3 minutes even if both processors fail.'
    b.sheet('1_processor','Power, processor and data line'); b.block('Power in','F1 stays on after an emergency stop, so the lights and the data line stay alive. All pump power is on sheets 2 and 3.'); b.J('F1 24 V, 0 V, B1',['+24V_F1','GND','B1_A','B1_B']); b.TVS('SMCJ33A','+24V_F1'); b.flag('+24V_F1','GND')
    b.buck33('+24V_F1'); b.flag('+3V3')
    b.block('Processor','Stops every pump when no order comes for 0.5 s. Its program is not written yet.'); b.c031({'PA0':'IS_P01','PA1':'IS_P02','PA2':'V_F5','PA3':'V_F6','PA4':'V_F7','PA5':'V_FINE','PA6':'V_BASE','PA7':'V_ACID','PB0':'T_BOARD','PB1':'STEP','PB4':'PWM_P01','PB5':'PWM_P02','PA9':'B1_TX','PA10':'B1_RX','PA12':'B1_DE','PB10':'SEL0','PB11':'SEL1','PB12':'SEL2','PB13':'DOSE_EN','PB14':'DIR','PB15':'M0','PA8':'M1','PC6':'M2','PC7':'DRV_FAULT','PA15':'DOSE_TIMEOUT','PD0':'INH_P01','PD1':'INH_P02','PB6':'L1','PB7':'L2','PB8':'L3','PB9':'L4','PC13':'L5','PD2':'L6','PD3':'L7','PB3':'L8','PB2':'LED_RUN','PF0':'ADR0'})
    b.R('1k','LED_RUN','LEDR'); b.LED('green','GND','LEDR'); b.R('10k','ADR0','+3V3'); b.JMP('address','ADR0','GND'); b.add('R','Device:Thermistor_NTC','10k NTC',{'1':'T_BOARD','2':'GND'},'any, 10k NTC B3950 0603',R0,'',True); b.R('10k','+3V3','T_BOARD')
    b.rs485('Data line B1','B1_TX','B1_RX','B1_DE','B1_A','B1_B')
    b.sheet('2_dosing','Dosing pumps'); b.block('One pump at a time, and never too long','U* picks one of eight, so two drivers can never be on together. The timer starts with pumps A, B, C, E or D and cuts them after 160 to 215 s.\nThe longest real dose in 85 simulated cases is 96 s. The two fine pumps run up to 563 s and are watched by the outlet check instead.')
    b.add('U','74xx:74HC138','74HC138',{'A0':'SEL0','A1':'SEL1','A2':'SEL2','~{E0}':'DOSE_TIMEOUT','~{E1}':'GND','E2':'DOSE_EN','~{Y0}':'EN_DP-A','~{Y1}':'EN_DP-B','~{Y2}':'EN_DP-C','~{Y3}':'EN_DP-E','~{Y4}':'EN_DP-U','~{Y5}':'EN_DP-F','~{Y6}':'EN_DP-D','~{Y7}':'NC','VCC':'+3V3','GND':'GND'},'any, 74HC138PW','Package_SO:TSSOP-16_4.4x5mm_P0.65mm')
    b.add('U','74xx:74HC4060','74HC4060',{'Q14':'DOSE_TIMEOUT','CLR':'TIMER_CLR','11':'OSC_IN','10':'OSC_R','9':'OSC_C',**{q:'NC' for q in('Q4','Q5','Q6','Q7','Q8','Q9','Q10','Q12','Q13')},'VDD':'+3V3','VSS':'GND'},'any, 74HC4060PW','Package_SO:TSSOP-16_4.4x5mm_P0.65mm')
    b.add('U','74xx:74HC00','74HC00',{'1':'SEL1','2':'SEL1','3':'NOT_SEL1','4':'SEL2','5':'NOT_SEL1','6':'NOT_FINE','9':'DOSE_EN','10':'NOT_FINE','8':'TIMER_CLR','12':'GND','13':'GND','11':'NC','14':'+3V3','7':'GND'},'any, 74HC00PW','Package_SO:TSSOP-14_4.4x5mm_P0.65mm')
    b.R('10k','DOSE_EN','GND',note='off after a reset'); b.R('10k','SEL0','GND'); b.R('10k','SEL1','GND'); b.R('10k','SEL2','GND'); b.R('100k','OSC_R','OSC_N'); b.C('100nF C0G','OSC_C','OSC_N','1206'); b.R('470k','OSC_IN','OSC_N'); b.D('1N4148W','OSC_IN','DOSE_TIMEOUT','Diode_SMD:D_SOD-123',note='stops the clock once it has tripped'); b.R('10k','DOSE_TIMEOUT','GND'); b.C('100nF','+3V3'); b.C('100nF','+3V3'); b.C('100nF','+3V3'); b.R('10k','DRV_FAULT','+3V3'); b.R('10k','DRV_WAKE','+3V3')
    b.block('Power for the dosing pumps','F7: stock pumps. K3 is the changeover relay outside this board: its first pole feeds either the fine acid pump or the pH up pump,\nits second pole feeds the acid pump only while the first rests. So acid and pH up can never have power together.')
    b.J('F7, K3 fine acid, K3 pH up, K3 acid, 0 V',['+24V_F7','+24V_K3_FINE','+24V_K3_BASE','+24V_K3_ACID','GND','GND'])
    for r,n in(('+24V_F7','V_F7'),('+24V_K3_FINE','V_FINE'),('+24V_K3_BASE','V_BASE'),('+24V_K3_ACID','V_ACID')): b.TVS('SMAJ33A',r,fp='Diode_SMD:D_SMA'); b.CE('100uF 50V',r,'Panasonic EEE-FK1H101P','Capacitor_SMD:CP_Elec_8x10.5'); b.sense(r,n); b.flag(r)
    for i,(p,r,cur) in enumerate(PUMPS):
        if i==4: b.sheet('3_dosing_acid_base','Dosing pumps for acid and pH up')
        t=p[-1]; rt={1.2:'17.4k',.7:'36.5k',.4:'73.2k'}[cur]; b.block(f'Driver {p}',f'{cur} A at most: 3.3 V x 10k / (10k + {rt}) / (5 x 0.2 ohm). Set it from the motor\'s label.')
        b.add('U','ndm3:DRV8825','DRV8825',{'STEP':'STEP','DIR':'DIR','~{ENBL}':'EN_'+p,'MODE0':'M0','MODE1':'M1','MODE2':'M2','DECAY':'NC','~{RESET}':'DRV_WAKE','~{SLEEP}':'DRV_WAKE','~{FAULT}':'DRV_FAULT','~{HOME}':'NC','AVREF':t+'_REF','BVREF':t+'_REF','V3P3OUT':t+'_V3','NC':'NC','VMA':r,'VMB':r,'VCP':t+'_VCP','CP1':t+'_CP1','CP2':t+'_CP2','AOUT1':t+'_A1','AOUT2':t+'_A2','ISENA':t+'_SA','BOUT1':t+'_B1','BOUT2':t+'_B2','ISENB':t+'_SB','GND':'GND','PAD':'GND'},'TI DRV8825PWPR','Package_SO:HTSSOP-28-1EP_4.4x9.7mm_P0.65mm_EP3.4x9.5mm_ThermalVias')
        b.J(p,[t+'_A1',t+'_A2',t+'_B1',t+'_B2']); b.R('0.2 1W',t+'_SA','GND','any, 0.2 ohm 1% 1 W 1206',R12); b.R('0.2 1W',t+'_SB','GND','any, 0.2 ohm 1% 1 W 1206',R12); b.R(rt,t+'_V3',t+'_REF'); b.R('10k',t+'_REF','GND'); b.C('470nF',t+'_V3'); b.C('10nF 50V',t+'_CP1',t+'_CP2'); b.C('100nF 50V',t+'_VCP',r); b.C('100nF 50V',r); b.C('4.7uF 50V',r,size='1210')
    b.sheet('4_pumps_lights','Batch pump, water pump and lights')
    for p,r,k in(('P-01','+24V_F5','P01'),('P-02','+24V_F6','P02')):
        b.block(f'Speed driver {p}','20 kHz pulses. The chip measures the motor current itself: 4.5 A reads as about 0.9 V, to be set by a test.'); b.add('U','Power_Management:BTN8982TA','BTN8982TA',{'IN':'PWM_'+k,'INH':'INH_'+k,'SR':k+'_SR','IS':k+'_IS','1':'GND','7':r,'4':k+'_OUT','8':k+'_OUT'},'Infineon BTN8982TAAUMA1','Package_TO_SOT_SMD:TO-263-7_TabPin8')
        b.J(f'{p} and fuse {r[-2:]}',[r,'GND',k+'_OUT','GND']); b.R('10k','INH_'+k,'GND',note='off after a reset'); b.R('10k','PWM_'+k,'GND'); b.R('510',k+'_SR','GND'); b.R('3.9k',k+'_IS','GND'); b.R('1k',k+'_IS','IS_'+k); b.C('100nF','IS_'+k); b.CE('220uF 50V',r,'Panasonic EEE-FK1H221P','Capacitor_SMD:CP_Elec_10x10.5'); b.CE('220uF 50V',r,'Panasonic EEE-FK1H221P','Capacitor_SMD:CP_Elec_10x10.5'); b.C('100nF 50V',r); b.TVS('SMCJ33A',r); b.sense(r,'V_F'+r[-1]); b.D('SS54',k+'_OUT','GND','Diode_SMD:D_SMC','Device:D_Schottky'); b.flag(r)
    b.block('Filler lights','One light at a time is the program\'s rule. LD-1 gets 24 V and eight switched returns.'); b.add('U','Transistor_Array:ULN2803A','ULN2803A',{**{f'I{i}':f'L{i}' for i in range(1,9)},**{f'O{i}':f'LD_{i}' for i in range(1,9)},'COM':'+24V_LD','GND':'GND'},'TI ULN2803ADWR','Package_SO:SOIC-18W_7.5x11.6mm_P1.27mm'); b.J('LD-1',['+24V_LD']+[f'LD_{i}' for i in range(1,9)]); b.PF('0.5A 33V','+24V_F1','+24V_LD','Littelfuse 1812L050/33 or like')
    return b
# ================================================================ sensor boards on data line B1
def node(b,title,extra,rs='Data line B1'):
    b.block('Cable','24 V, 0 V and data line B1 in one cable'); b.J('24 V, 0 V, B1',['+24V_F1','GND','B1_A','B1_B']); b.TVS('SMAJ33A','+24V_F1',fp='Diode_SMD:D_SMA'); b.flag('+24V_F1','GND'); b.ldo('+24V_F1','+3V3','3.3')
    b.block('Processor',title); b.c031({'PA2':'B1_TX','PA3':'B1_RX','PA1':'B1_DE','PC14':'ADR0','PC15':'ADR1','PB6':'LED_RUN',**extra},c011=True); b.R('1k','LED_RUN','LEDR'); b.LED('green','GND','LEDR')
    for a in('ADR0','ADR1'): b.R('10k',a,'+3V3'); b.JMP('address',a,'GND')
    b.rs485(rs,'B1_TX','B1_RX','B1_DE','B1_A','B1_B')
def wb1():
    b=B('WB-1_scale_board','WB-1 Scale board'); b.intro='Used in the prototype and in production. Reads mixing tank scale WT-01 and acid bottle scale WT-02.\nReplaces the bought amplifier (225 dollars) and sits near the scales, so the tiny signals travel a short way.'
    b.sheet('1_scales','Scales'); node(b,'Averages ten readings a second and answers on B1. Its program is not written yet.',{'PA4':'AD_CH','PA5':'AD_CLK','PA6':'AD_DATA','PA7':'AD_ON'})
    b.block('5 V for the scales','About 25 mA for two 400 ohm scales. The resistor takes half of the heat.'); b.R('330 1W','+24V_F1','V5IN','any, 330 ohm 1 W 2512','Resistor_SMD:R_2512_6332Metric'); b.add('U','Regulator_Linear:LM2936-5.0','LM2936-5.0',{'VI':'V5IN','GND':'GND','VO':'+5VA'},'TI LM2936MP-5.0','Package_TO_SOT_SMD:SOT-223-3_TabPin2'); b.C('1uF 50V','V5IN',size='0805'); b.C('47uF 10V','+5VA',size='1210'); b.C('100nF','+5VA'); b.flag('V5IN')
    b.block('Two-channel converter','24 bits, 10 readings a second. It compares the signal with the same 5 V that feeds the scale, so a drift of the 5 V cancels.'); b.add('U','Analog_ADC:ADS1232IPW','ADS1232',{'DVDD':'+3V3','AVDD':'+5VA','DGND':'GND','AGND':'GND','CLKIN/XTAL1':'AD_INT','XTAL2':'NC','TEMP':'GND','A0':'AD_CH','9':'CAPA','10':'CAPB','AINP1':'T_P','AINN1':'T_N','AINP2':'A_P','AINN2':'A_N','REFP':'REFP','REFN':'REFN','GAIN0':'+3V3','GAIN1':'+3V3','SPEED':'GND','~{PWDN}':'AD_ON','SCLK':'AD_CLK','~{DRDY}/DOUT':'AD_DATA'},'TI ADS1232IPWR','Package_SO:TSSOP-24_4.4x7.8mm_P0.65mm')
    b.C('100nF C0G','CAPA','CAPB','1206'); b.C('100nF','+3V3'); b.C('100nF','+5VA'); b.R('100','AD_INT','GND',note='low: the chip uses its own clock'); b.R('10k','AD_ON','GND'); b.R('100','+5VA','REFP'); b.R('100','GND','REFN'); b.C('1uF','REFP','REFN','0805')
    for t,n in(('T','WT-01'),('A','WT-02')):
        b.block('Input '+n); b.J(f'{n}: 5 V, 0 V, +, -, shield',['+5VA','GND',t+'_IP',t+'_IN','GND']); b.R('1k',t+'_IP',t+'_P'); b.R('1k',t+'_IN',t+'_N'); b.C('100nF C0G',t+'_P',t+'_N','1206'); b.C('10nF C0G',t+'_P'); b.C('10nF C0G',t+'_N'); b.add('D','Diode:SM712_SOT23','PESD5V0S2BT',{'1':t+'_IP',"2":t+'_IN','3':'GND'},'Nexperia PESD5V0S2BT','Package_TO_SOT_SMD:SOT-23')
    return b
def lt():
    b=B('LT_level_strip','LT Level strip, four per machine'); b.intro='Used in the prototype and in production, on stock tanks A, B, C and the water tank.\nCopper plates on the strip feel the liquid through the tank wall. The chip on the first plan speaks a line made for a few centimeters,\nso each strip now has its own small processor and answers on data line B1 like every other sensor.'
    b.sheet('1_strip','Level strip'); node(b,'Turns the four plate readings into a level. Its program is not written yet.',{'PA9/PA11':'I2C_SCL','PA10/PA12':'I2C_SDA'})
    b.block('Sensing','E1 runs over the whole height. E2 at the bottom always sees liquid and E3 at the top never does: they correct for wall, temperature and age.\nE4 is a shield behind the plates, driven by the chip. It must be tried on the real black tank wall first.'); b.add('U','ndm3:FDC1004DGS','FDC1004',{'SHLD1':'SHIELD','CIN1':'E_LEVEL','CIN2':'E_LIQUID','CIN3':'E_AIR','CIN4':'NC','SHLD2':'NC','GND':'GND','VDD':'+3V3','SCL':'I2C_SCL','SDA':'I2C_SDA'},'TI FDC1004DGSR','Package_SO:VSSOP-10_3x3mm_P0.5mm')
    for n,e in(('level plate','E_LEVEL'),('liquid plate','E_LIQUID'),('air plate','E_AIR'),('shield','SHIELD')): b.add('E','ndm3:PAD_ELECTRODE',n,{'1':e},'copper only','')
    b.R('4.7k','I2C_SCL','+3V3'); b.R('4.7k','I2C_SDA','+3V3'); b.C('1uF','+3V3'); b.C('100nF','+3V3')
    return b
def ld1():
    b=B('LD-1_light_board','LD-1 Light board'); b.intro='Used in the prototype and in production. Seven filler lights and one light inside the cabinet, 24 V.'
    b.sheet('1_lights','Lights'); b.block('Cable from SB-1'); b.J('LD-1',['+24V_LD']+[f'LD_{i}' for i in range(1,9)]); b.flag('+24V_LD')
    N=['tank A','tank B','tank C','acid','EC stock','spare bottle','pH up','inside']
    for i,n in enumerate(N,1):
        k=2 if i==8 else 1; b.block(f'Light {i}: {n}','Six white LEDs in a row at 20 mA' if 1 else '')
        for m in range(k):
            p='+24V_LD'
            for j in range(6): q=f'L{i}{"ab"[m]}{j}'; b.add('D','Device:LED','white',{'A':p,'K':q},'Cree JB2835AWT-W or like, 2835','LED_SMD:LED_PLCC_2835','',True); p=q
            b.R('300 0.25W',p,f'LD_{i}','any, 300 ohm 1206',R12)
    return b
# ================================================================ OS-1: outlet check, water stop and watchdog
def os1():
    b=B('OS-1_safety_board','OS-1 Safety board: outlet check, water stop, watchdog'); b.intro='Production. The prototype uses a second bought controller and a bought watchdog relay for the same jobs.\nStands apart from the main controller: own fuse F2, own processor, own probes, and light instead of copper between the two boards.\nThree independent stops: the watchdog (no processor in it), the outlet check (K4) and the water stop (K5).'
    b.sheet('1_processor','Power, processor and probes'); b.block('Power in'); b.J('F2 24 V, 0 V',['+24V_F2','GND']); b.TVS('SMCJ33A','+24V_F2'); b.flag('+24V_F2','GND'); b.buck33('+24V_F2'); b.flag('+3V3')
    b.block('Processor','Runs OutletStop and WaterStop from the controller code. Another kind of chip than the main controller, so one chip fault cannot hit both.'); b.c031({'PA9':'PR_TX','PA10':'PR_RX','PA12':'PR_DE','PA2':'LK_TX','PA3':'LK_RX','PB4':'K4_PULSE','PB5':'K5_PULSE','PB0':'FINE','PA0':'FT01_IN','PA1':'V_F2','PA4':'V_K4','PA5':'V_SVS','PA6':'V_IV','PA7':'V_LST','PB13':'LED_OK','PB14':'LED_TRIP'})
    b.R('1k','LED_OK','LK1'); b.LED('green','GND','LK1'); b.R('1k','LED_TRIP','LK2'); b.LED('red','GND','LK2'); b.sense('+24V_F2','V_F2')
    g,_=b.iso485('Outlet probes AT-03 and AT-04','PR_TX','PR_RX','PR_DE','PR_A','PR_B','+24V_F2'); b.block('Probe sockets'); b.J('AT-03',['+12V_PR_ISO',g,'PR_A','PR_B']); b.J('AT-04',['+12V_PR_ISO',g,'PR_A','PR_B'])
    b.sheet('2_stops','Outlet stop and water stop')
    b.block('Outlet stop: holds relay K4','K4 stays on only while the processor keeps pulsing 1,000 times a second. A frozen or dead processor, or a pin stuck high or low, lets it drop.')
    def pump(p,o,out,sup): b.C('100nF',p,o+'_X'); b.add('D','Diode:BAT54S','BAT54S',{'1':'GND','2':o,'3':o+'_X'},'any, BAT54S','Package_TO_SOT_SMD:SOT-23'); b.C('1uF',o); b.R('100k',o,'GND'); b.coil(o,out,sup)
    pump('K4_PULSE','K4_HOLD','K4_COIL','+24V_F2'); b.J('K4 coil, K4 contact seen',['+24V_F2','K4_COIL','K4_SEEN','GND']); b.sense('K4_SEEN','V_K4')
    b.block('Water stop: relay K5 on this board','In series with both house water valves. Opens when the tray sensor is wet, cut or no longer read for 2 s,\nafter 90 L with no pause, or after 30 minutes. The largest real refill, with a slow tap, is 72 L in 18 minutes.\nIt has its own inputs on flow meter FT-01 and tray sensor LS-T.'); pump('K5_PULSE','K5_HOLD','K5_COIL','+24V_F2')
    b.add('K','Relay:G6S-2','G6S-2 DC24',{'1':'+24V_F2','12':'K5_COIL','4':'SVS_IN','5':'SVS_OUT','3':'NC','9':'IV_IN','8':'IV_OUT','10':'NC'},'Omron G6S-2 DC24','Relay_THT:Relay_DPDT_Omron_G6S-2'); b.J('SV-S and IV-01: in from PLC-1, out to the valve',['SVS_IN','SVS_OUT','GND','IV_IN','IV_OUT','GND']); b.D('S1M','SVS_OUT','GND'); b.D('S1M','IV_OUT','GND'); b.sense('SVS_IN','V_SVS'); b.sense('IV_IN','V_IV'); b.J('FT-01 pulse and LS-T, from PLC-1',['FT01_P','LST_S','GND']); b.R('100k','FT01_P','FT01_IN',note='a fault here cannot pull the meter line down'); b.C('100pF','FT01_IN'); b.R('100k','LST_S','V_LST',note='a fault here cannot pull the sensor line down'); b.C('10nF','V_LST')
    b.sheet('3_watchdog','Watchdog and link to the main controller'); b.ldo('+24V_F2','+5V_B','5.0','Only for watchdog B, so one bad supply cannot hold both relays.')
    b.block('Watchdog A: timer chip','Every pulse starts the 0.75 s timer again. No pulse, no relay.'); b.add('U','74xx:74HC123','74HC123',{'1':'GND','2':'HB_A','3':'+3V3','4':'NC','13':'WDA_ON','14':'GND','15':'WDA_RC','9':'GND','10':'GND','11':'GND','5':'NC','12':'NC','6':'NC','7':'NC','16':'+3V3','8':'GND'},'Nexperia 74HC123PW','Package_SO:TSSOP-16_4.4x5mm_P0.65mm'); b.R('332k','+3V3','WDA_RC'); b.C('4.7uF 25V','WDA_RC',size='1206'); b.R('10k','HB_A','+3V3'); b.C('100nF','+3V3'); b.R('100k','WDA_ON','GND'); b.coil('WDA_ON','WDA_COIL','+24V_F2')
    b.add('K','Relay:G6S-2','G6S-2 DC24',{'1':'+24V_F2','12':'WDA_COIL','4':'CH1_IN','5':'CH1_OUT','3':'NC','9':'+24V_F2','8':'WDA_SEEN','10':'LAMP_A'},'Omron G6S-2 DC24','Relay_THT:Relay_DPDT_Omron_G6S-2')
    b.block('Watchdog B: emptying capacitor','Another principle on purpose. Every falling edge opens Q* for 5 ms and fills the 2.2 uF. It empties below a third of the supply 0.6 to 0.9 s later.\nA pulse that stays high or low cannot fill it. (A first version with a charge pump failed the simulation: it held on for many seconds.)'); b.R('1k','HB_B','+5V_B'); b.C('100nF','HB_B','WDB_G'); b.R('47k','+5V_B','WDB_G'); b.Q('BSS84','WDB_G','WDB_F','+5V_B'); b.R('100','WDB_F','WDB_V'); b.C('2.2uF 25V','WDB_V',size='1206'); b.R('316k','WDB_V','GND'); b.R('200k','+5V_B','WDB_REF'); b.R('100k','WDB_REF','GND'); b.C('100nF','WDB_REF')
    b.add('U','Comparator:LMV331','LMV331',{'+':'WDB_V','-':'WDB_REF','V-':'GND','V+':'+5V_B','4':'WDB_ON'},'TI LMV331IDBVR','Package_TO_SOT_SMD:SOT-23-5'); b.R('10k','WDB_ON','+5V_B'); b.C('100nF','+5V_B'); b.coil('WDB_ON','WDB_COIL','+24V_F2')
    b.add('K','Relay:G6S-2','G6S-2 DC24',{'1':'+24V_F2','12':'WDB_COIL','4':'CH2_IN','5':'CH2_OUT','3':'NC','9':'+24V_F2','8':'WDB_SEEN','10':'LAMP_B'},'Omron G6S-2 DC24','Relay_THT:Relay_DPDT_Omron_G6S-2')
    b.block('Emergency stop channels and red lamp','Contact A is in channel 1 and contact B in channel 2, between stop button S0 and safety relay SR-1.\nEither one opening stops the machine. A resting relay also lights the red lamp H1 without any processor.'); b.J('S0 to SR-1, two channels',['CH1_IN','CH1_OUT','CH2_IN','CH2_OUT']); b.J('red lamp H1',['H1_LAMP','GND']); b.D('SS14','H1_LAMP','LAMP_A',sym='Device:D_Schottky'); b.D('SS14','H1_LAMP','LAMP_B',sym='Device:D_Schottky')
    b.block('Link to PLC-1, through light','PLC-1 feeds its own side of the couplers. Nothing on that cable can power anything here.\nIt can only pulse, ask for a test and send the strength limit. P_FINE is low while all is well, so a cut cable counts as a stop.')
    opt=lambda n:b.add('U','Isolator:TLP293-4','TLP293-4',n,'Toshiba TLP293-4(GB)','Package_SO:SOIC-16_4.55x10.3mm_P1.27mm')
    opt({'1':'HBA_LED','2':'P_HB','16':'HB_A','15':'GND','3':'HBB_LED','4':'P_HB','14':'HB_B','13':'GND','5':'TXD_LED','6':'P_TX','12':'LK_RX','11':'GND','7':'P_3V3','8':'P_3V3','10':'GND','9':'GND'}); opt({'1':'RXD_LED','2':'LK_TX','16':'P_RX','15':'P_GND','3':'FIN_LED','4':'GND','14':'P_FINE','13':'P_GND','5':'WAS_LED','6':'GND','12':'P_WDA','11':'P_GND','7':'WBS_LED','8':'GND','10':'P_WDB','9':'P_GND'})
    b.J('PLC-1 link',['P_3V3','P_GND','P_HB','P_TX','P_RX','P_FINE','P_WDA','P_WDB']); b.R('390','P_3V3','HBA_LED'); b.R('390','P_3V3','HBB_LED'); b.R('390','P_3V3','TXD_LED'); b.R('2.2k','LK_RX','+3V3'); b.R('390','+3V3','RXD_LED'); b.R('390','FINE','FIN_LED'); b.R('4.7k 0.25W','WDA_SEEN','WAS_LED','any, 4.7k 1206',R12); b.R('4.7k 0.25W','WDB_SEEN','WBS_LED','any, 4.7k 1206',R12); b.flag('P_GND','P_3V3')
    return b
# ================================================================ PLC-1: controller board
VALVES=[('SV-S','Q1'),('IV-01','Q2'),('FV-01','Q3'),('CV-01','Q4'),('RV-01','Q5'),('WV-01','Q7')]+[(f'ZV-{i}',f'Q{7+i}') for i in range(1,10)]
def plc1():
    b=B('PLC-1_controller','PLC-1 Controller board'); b.intro='Production. The prototype uses a bought controller with output modules for the same jobs.\nRuns ndm3_core.h with no screen and no network. Terminal names Q, I, U and B are those of the wiring diagrams.\nIt cannot overrule the stop button, the watchdog, the high switch or the outlet check: their contacts are in the power lines, not in this board.'
    b.sheet('1_power','Power'); b.block('Power in','F1 is always on. F8 and F9 come after K1 and K2, F10 after K4 as well, so an emergency stop takes the power from every valve whatever this board does.'); b.J('F1 24 V, 0 V',['+24V_F1','+24V_F1','GND','GND']); b.J('F8, F9, F10, 0 V',['+24V_F8','+24V_F8','+24V_F9','+24V_F10','GND','GND','GND'])
    for r in('+24V_F1','+24V_F8','+24V_F9','+24V_F10'): b.TVS('SMCJ33A',r); b.CE('100uF 50V',r,'Panasonic EEE-FK1H101P','Capacitor_SMD:CP_Elec_8x10.5'); b.flag(r)
    b.flag('GND'); b.buck33('+24V_F1'); b.flag('+3V3')
    b.buck('24 V to 5.1 V, 3 A, for the screen computer','+24V_F1','+5V_PI','53.6k','10k','11.8k','10nF','10uH','APV APH1040-100 or like, 10 uH 5 A','SS54',4,'BK5','On its own converter, so a fault in the screen computer cannot stop the controller.')
    b.block('Screen'); b.J('5.1 V to the screen computer',['+5V_PI','GND']); b.J('24 V to the screen',['+24V_HMI','GND']); b.PF('1.1A 33V','+24V_F1','+24V_HMI','Littelfuse 1812L110/33 or like')
    b.sheet('2_processor','Processor and memory'); n={f'GPIO{i}':'NC' for i in range(40)}; n.update({f'GPIO{40+i}/ADC{i}':'NC' for i in range(8)})
    n.update({'GPIO0':'LOG_CS','GPIO1':'FT01','GPIO2':'FT02','GPIO3':'FT03','GPIO4':'B2_TX','GPIO5':'B2_RX','GPIO6':'B2_DE','GPIO7':'EC_OFF','GPIO8':'SDA','GPIO9':'SCL','GPIO10':'RTC_INT','GPIO11':'LED_RUN','GPIO12':'B1_TX','GPIO13':'B1_RX','GPIO14':'B1_DE','GPIO16':'B3_TX','GPIO17':'B3_RX','GPIO18':'B3_DE','GPIO19':'OS_TX','GPIO20':'OS_RX','GPIO21':'OS_FINE','GPIO22':'HEARTBEAT','GPIO23':'WD_A','GPIO24':'WD_B','GPIO26':'SR_CLK','GPIO27':'SR_OUT','GPIO28':'SR_IN','GPIO29':'SR_LATCH','GPIO30':'OUT_OFF','GPIO32':'I4','GPIO33':'I6','GPIO34':'I7','GPIO35':'I8','GPIO36':'U1','GPIO38':'LS_EXC','GPIO40/ADC0':'U5','GPIO41/ADC1':'U6','GPIO42/ADC2':'I5','GPIO43/ADC3':'V_F1','GPIO44/ADC4':'V_F8','GPIO45/ADC5':'V_F10'})
    n.update({'IOVDD':'+3V3','USB_OTP_VDD':'+3V3','QSPI_IOVDD':'+3V3','ADC_AVDD':'+3V3A','VREG_VIN':'+3V3','VREG_AVDD':'VREG_AV','VREG_LX':'VREG_LX','VREG_FB':'+1V1','VREG_PGND':'GND','DVDD':'+1V1','GND':'GND','XIN':'XIN','XOUT':'XOUT','SWCLK':'SWCLK','SWDIO':'SWDIO','RUN':'RUN','USB_DM':'USB_DM','USB_DP':'USB_DP','QSPI_SD0':'QD0','QSPI_SD1':'QD1','QSPI_SD2':'QD2','QSPI_SD3':'QD3','QSPI_SCLK':'QCLK','~{QSPI_SS}':'QCS'})
    b.block('Processor','Two 150 MHz cores with a floating point unit, on open tools. It starts only programs signed with our key, once the key is burned in.'); b.add('U','ndm3:RP2350B','RP2350B',n,'Raspberry Pi RP2350B, stepping A4 or later','Package_DFN_QFN:QFN-80-1EP_10x10mm_P0.4mm_EP3.4x3.4mm_ThermalVias')
    for _ in range(9): b.C('100nF','+3V3')
    for _ in range(3): b.C('100nF','+1V1')
    b.L('3.3uH','VREG_LX','+1V1','Abracon AOTA-B201610S3R3-101-T','Inductor_SMD:L_Cenker_CKCS201610'); b.C('4.7uF','+1V1',size='0805'); b.C('4.7uF','+3V3',size='0805'); b.R('33','+3V3','VREG_AV'); b.C('4.7uF','VREG_AV',size='0805'); b.R('33','+3V3','+3V3A'); b.C('4.7uF','+3V3A',size='0805'); b.C('100nF','+3V3A'); b.flag('+1V1','+3V3A','VREG_AV')
    b.block('Clock, start and programming'); b.add('Y','Device:Crystal_GND24','12 MHz',{'1':'XIN','3':'XT2','2':'GND','4':'GND'},'Abracon ABM8-272-T3','Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm'); b.R('1k','XOUT','XT2'); b.C('15pF C0G','XIN'); b.C('15pF C0G','XT2'); b.add('U','Power_Supervisor:TPS3839DBZ','TPS3839K33',{'VDD':'+3V3','GND':'GND','~{RESET}':'RUN'},'TI TPS3839K33DBZR','Package_TO_SOT_SMD:SOT-23'); b.J('programming',['+3V3','SWDIO','GND','SWCLK','RUN'],'HDR'); b.R('1k','LED_RUN','LEDR'); b.LED('green','GND','LEDR'); b.add('SW','Switch:SW_Push','load program',{'1':'BOOT','2':'GND'},'any, 6x6 mm push button','Button_Switch_SMD:SW_SPST_TL3342'); b.R('1k','QCS','BOOT')
    b.block('Program memory and log memory','16 MB each. Two years of logs at one 64-byte line a minute is 67 MB, so the log keeps every event and hourly totals: about 5 MB.')
    fl=lambda cs,nm:b.add('U','Memory_Flash:W25Q128JVS',nm,{'~{CS}':cs,'2':'QD1','3':'QD2','5':'QD0','7':'QD3','CLK':'QCLK','VCC':'+3V3','GND':'GND'},'Winbond W25Q128JVSIQ','Package_SO:SOIC-8_5.3x5.3mm_P1.27mm')
    fl('QCS','W25Q128JV'); fl('LOG_CS','W25Q128JV'); b.R('10k','LOG_CS','+3V3'); b.C('100nF','+3V3'); b.C('100nF','+3V3')
    b.block('Saved totals and clock','The totals go to a memory that does not wear out. The clock runs for days on its capacitor.'); b.add('U','Memory_NVRAM:FM24CL16B','FM24CL16B',{'1':'NC','2':'NC','3':'NC','SDA':'SDA','SCL':'SCL','WP':'GND','VDD':'+3V3','VSS':'GND'},'Infineon FM24CL16B-G','Package_SO:SOIC-8_3.9x4.9mm_P1.27mm'); b.add('U','Timer_RTC:RV-3028-C7','RV-3028-C7',{'SDA':'SDA','SCL':'SCL','~{INT}':'RTC_INT','CLKOUT':'NC','EVI':'GND','VDD':'+3V3','VBACKUP':'VCAP','VSS':'GND'},'Micro Crystal RV-3028-C7','Package_SON:MicroCrystal_C7_SON-8_1.5x3.2mm_P0.9mm'); b.R('4.7k','SDA','+3V3'); b.R('4.7k','SCL','+3V3'); b.R('10k','RTC_INT','+3V3'); b.CE('0.22F 5.5V','VCAP','Eaton KR-5R5H224-R or like','Capacitor_THT:CP_Radial_D14.0mm_P5.00mm'); b.C('100nF','+3V3'); b.C('100nF','+3V3'); b.flag('VCAP')
    b.sheet('3_outputs','Switched 24 V outputs'); b.block('Output memory','24 outputs from four processor pins. They stay off until the program has checked itself and pulls OUT_OFF low.')
    qn=[f'O{i}' for i in range(24)]
    for i in range(3): b.add('U','74xx:74HC595','74HC595',{'SER':'SR_OUT' if i==0 else f'SRQ{i}',"QH'":f'SRQ{i+1}' if i<2 else 'NC','SRCLK':'SR_CLK','RCLK':'SR_LATCH','~{SRCLR}':'RUN','~{OE}':'OUT_OFF',**{'Q'+'ABCDEFGH'[j]:qn[i*8+j] for j in range(8)},'VCC':'+3V3','GND':'GND'},'any, 74HC595PW','Package_SO:TSSOP-16_4.4x5mm_P0.65mm')
    b.R('10k','OUT_OFF','+3V3',note='all outputs off after a reset')
    for _ in range(3): b.C('100nF','+3V3')
    o=0; ST=[]
    def quad(title,rail,tags,note=''):
        nonlocal o; b.block(title,note); k=len(ST)//2+1; m={'VBB':rail,'GND1/2':'GND','GND3/4':'GND','ST1/2':f'ST{2*k-1}','ST3/4':f'ST{2*k}'}; ST.extend([f'ST{2*k-1}',f'ST{2*k}'])
        for j in range(4):
            t=tags[j] if j<len(tags) else None; m[f'IN{j+1}']=qn[o] if t else 'GND'; m[f'OUT{j+1}']='OUT_'+t if t else 'NC'; o+=bool(t)
        b.add('U','Driver_FET:ITS716G','ITS716G',m,'Infineon ITS716GFUMA1 or BTS716GXUMA1','Package_SO:Infineon_PG-DSO-20-32')
        for t in tags:
            if t[0] in'SIFCRWZA' : b.D('S1M','OUT_'+t,'GND')
        b.C('100nF 50V',rail); b.R('10k',f'ST{2*k-1}','+3V3'); b.R('10k',f'ST{2*k}','+3V3')
    quad('Fuse F8: SV-S, IV-01, FV-01, CV-01','+24V_F8',['SV-S','IV-01','FV-01','CV-01'],'SV-S and IV-01 run through relay K5 on OS-1. FV-01 runs through the hard contact of high switch LSHH-M.'); quad('Fuse F8: RV-01, WV-01, ZV-1, ZV-2','+24V_F8',['RV-01','WV-01','ZV-1','ZV-2']); quad('Fuse F8: ZV-3 to ZV-6','+24V_F8',['ZV-3','ZV-4','ZV-5','ZV-6']); quad('Fuse F8: ZV-7 to ZV-9','+24V_F8',['ZV-7','ZV-8','ZV-9']); quad('Fuse F9: air pumps','+24V_F9',['AP-01','AP-02','AP-03']); quad('Fuse F1: lamps and horn','+24V_F1',['H1','H2','H3','H4'],'H1 is also lit by the watchdog on OS-1, so it works when this board is dead.')
    b.block('SV-01 on fuse F10, and relay K3','SV-01 has its own chip because its power comes through K4, the relay of the outlet check.')
    for t,r in(('SV-01','+24V_F10'),('K3','+24V_F1')): b.add('U','ndm3:ITS4141N','ITS4141N',{'IN':qn[o],'GND':'GND','VBB':r,'OUT':'OUT_'+t},'Infineon ITS4141NHUMA1','Package_TO_SOT_SMD:SOT-223-3_TabPin2'); o+=1; b.D('S1M','OUT_'+t,'GND')
    b.outs=dict(zip([t for t in ['SV-S','IV-01','FV-01','CV-01','RV-01','WV-01']+[f'ZV-{i}' for i in range(1,10)]+['AP-01','AP-02','AP-03','H1','H2','H3','H4','SV-01','K3']],qn)); assert o==24,o
    b.sheet('4_terminals','Terminals of the outputs and check of the outputs'); T=lambda t:['OUT_'+t,'GND']
    b.block('Valves and pumps','FV-01: terminals 5 and 6 go to the closed contact of LSHH-M, 7 and 8 to the valve. An overfull tank opens that contact and stops its own filling.'); b.J('SV-S and IV-01 through OS-1; FV-01 through LSHH-M',T('SV-S')+T('IV-01')+['OUT_FV-01','FV01_RET','FV01_RET','GND']); b.J('CV-01, RV-01, WV-01, SV-01',T('CV-01')+T('RV-01')+T('WV-01')+T('SV-01')); b.J('ZV-1 to ZV-5',sum([T(f'ZV-{i}') for i in range(1,6)],[])); b.J('ZV-6 to ZV-9',sum([T(f'ZV-{i}') for i in range(6,10)],[])); b.J('AP-01, AP-02, AP-03, K3 coil',T('AP-01')+T('AP-02')+T('AP-03')+T('K3')); b.J('H1, H2, H3, H4, with BC-01',['H1_LAMP','GND']+T('H2')+T('H3')+T('H4')); b.D('SS14','H1_LAMP','OUT_H1',sym='Device:D_Schottky'); b.D('S1M','FV01_RET','GND')
    b.block('Read back','Every output chip reports a short circuit or overheating.'); inn=ST+['REV0','REV1','REV2','REV3']
    for i in range(2): b.add('U','74xx:74HC165','74HC165',{'~{PL}':'SR_LATCH','CP':'SR_CLK','~{CE}':'GND','DS':'GND' if i else 'SRB','Q7':'SRB' if i else 'SR_IN','~{Q7}':'NC',**{f'D{j}':inn[i*8+j] for j in range(8)},'VCC':'+3V3','GND':'GND'},'any, 74HC165PW','Package_SO:TSSOP-16_4.4x5mm_P0.65mm')
    for i in range(4): b.R('10k',f'REV{i}','+3V3'); b.JMP('board version',f'REV{i}','GND')
    b.C('100nF','+3V3'); b.C('100nF','+3V3')
    b.sheet('5_inputs','Inputs'); b.block('Sensor supply'); b.PF('0.2A 33V','+24V_F1','+24V_S','Littelfuse 1812L020/60 or like'); b.C('1uF 50V','+24V_S',size='0805')
    def di(t,x,gp,note,feed='+24V_S',wand=False):
        b.block(f'{t}: {x}',note); b.J(x,[feed if not wand else t+'_F',t+'_C'])
        if wand: b.R('4.7k 0.25W','+24V_S',t+'_F','any, 4.7k 1206',R12); b.R('10k',t+'_C','GND'); b.R('12k',t+'_C',gp)
        else: b.R('4.7k 0.25W',t+'_C','GND','any, 4.7k 1206',R12); b.R('22k',t+'_C',gp)
        b.R('3.3k',gp,'GND'); b.C('100nF',gp); b.add('D','Diode:BAT54S','BAT54S',{'1':'GND','2':'+3V3','3':gp},'any, BAT54S','Package_TO_SOT_SMD:SOT-23')
    di('N4','LSHH-M, second contact','I4','I4. 5 mA through the contact, closed when dry.'); di('N6','SR-1 on','I6','I6. Contact of the safety relay.'); di('N7','S1 reset','I7','I7. Second contact of the reset button.'); di('N8','S3 wand trigger','I8','I8. The wand hangs over water: 5 mA at most, even with both wires shorted.',wand=True); di('N1','PT-01','U1','U1. Pressure switch, closes at 2.6 bar.')
    b.loop('I5: LS-T, drip tray','LS_EXC','I5','LS-T','LST_C')
    b.block('Flow meters FT-01, FT-02, FT-03','Open-collector pulses, at most about 550 a second.')
    b.add('U','74xx:74HC14','74HC14',{'1':'F1_IN','2':'FT01','3':'F2_IN','4':'FT02','5':'F3_IN','6':'FT03','9':'GND','8':'NC','11':'GND','10':'NC','13':'GND','12':'NC','14':'+3V3','7':'GND'},'any, 74HC14PW','Package_SO:TSSOP-14_4.4x5mm_P0.65mm'); b.J('FT-01, FT-02, FT-03',['+24V_S','GND','F1_P','+24V_S','GND','F2_P','+24V_S','GND','F3_P']); b.J('FT-01 pulse and LS-T, to OS-1',['F1_P','LST_C','GND']); b.C('100nF','+3V3')
    for i in(1,2,3): b.R('2.2k',f'F{i}_P','+3V3'); b.R('1k',f'F{i}_P',f'F{i}_IN'); b.C('10nF',f'F{i}_IN')
    b.block('Voltages and temperature','U5 battery voltage from SP-1. U6 box temperature TT-P. The three supply readings show which relay is really closed.'); b.J('battery voltage from SP-1',['VBAT_SENSE','GND']); b.J('TT-P',['U6','GND']); b.R('10k','+3V3A','U6'); b.C('100nF','U6'); b.sense('VBAT_SENSE','U5','90.9k'); b.sense('+24V_F1','V_F1'); b.sense('+24V_F8','V_F8'); b.sense('+24V_F10','V_F10')
    b.sheet('6_data','Data lines'); b.rs485('B1: pump board, scales, level strips','B1_TX','B1_RX','B1_DE','B1_A','B1_B'); b.J('B1 with 24 V, two sockets in parallel',['+24V_S','GND','B1_A','B1_B']); b.J('B1 second socket',['+24V_S','GND','B1_A','B1_B'])
    g,_=b.iso485('B2: batch probes AT-01A, AT-01B, AT-02','B2_TX','B2_RX','B2_DE','B2_A','B2_B','+24V_F1')
    b.block('EC probe switch','Turns the EC probe off while the pH probes are read, if it disturbs them.'); b.add('U','Isolator:PC817','PC817',{'1':'ECO_LED','2':'GND','4':'ECO_G1','3':g},'any, PC817X or LTV-817S','Package_DIP:SMDIP-4_W9.53mm'); b.Q('AO3401A','ECO_G','+12V_EC_ISO','+12V_B2_ISO'); b.R('390','EC_OFF','ECO_LED'); b.R('10k','ECO_G1','+12V_B2_ISO'); b.Q('2N7002','ECO_G1','ECO_G2',g); b.R('10k','ECO_G','+12V_B2_ISO'); b.R('10k','ECO_G','ECO_G2')
    b.block('Probe sockets'); 
    for t,v in(('AT-01A','+12V_B2_ISO'),('AT-01B','+12V_B2_ISO'),('AT-02','+12V_EC_ISO')): b.J(t,[v,g,'B2_A','B2_B'])
    b.rs485('B3: crop-zone kits, socket X20','B3_TX','B3_RX','B3_DE','B3_LA','B3_LB',note='Up to 20 m of cable. The kits share the machine\'s 24 V, so isolation would gain nothing here.\nFuses and clamps take a wrong wire instead.'); b.PF('0.1A 60V','B3_LA','B3_A','Littelfuse 1812L010/60 or like'); b.PF('0.1A 60V','B3_LB','B3_B','Littelfuse 1812L010/60 or like'); b.TVS('SMAJ12CA','B3_A',fp='Diode_SMD:D_SMA'); b.TVS('SMAJ12CA','B3_B',fp='Diode_SMD:D_SMA'); b.J('X20 data',['B3_A','B3_B','GND'])
    b.block('Link to safety board OS-1','The light couplers are on OS-1. HEARTBEAT is the watchdog pulse Q24.'); b.J('OS-1 link',['+3V3_OS','GND','HEARTBEAT','OS_TX','OS_RX','OS_FINE','WD_A','WD_B']); b.PF('0.1A','+3V3','+3V3_OS','Littelfuse 1812L010/60 or like')
    for x in('OS_RX','OS_FINE','WD_A','WD_B'): b.R('2.2k',x,'+3V3')
    b.block('Screen computer','USB. The screen may ask, the controller decides.'); b.J('USB: 5 V sensed, D-, D+, 0 V',['USB_VB','USB_CM','USB_CP','GND']); b.R('27','USB_CM','USB_DM'); b.R('27','USB_CP','USB_DP'); b.add('U','Power_Protection:USBLC6-2SC6','USBLC6-2',{'1':'USB_CM','6':'USB_CM','3':'USB_CP','4':'USB_CP','5':'USB_VB','2':'GND'},'ST USBLC6-2SC6','Package_TO_SOT_SMD:SOT-23-6'); b.C('100nF','USB_VB')
    return b
# ================================================================ NB-K: crop kit controller
def nbk():
    b=B('NB-K_kit_board','NB-K Crop kit board'); b.intro='One in each crop-zone kit. Runs zone_kit.h: measures, airs and waters one crop, with or without the machine.\nIt has no output for a valve or a dosing pump, so it can never add anything to the tank.'
    b.sheet('1_kit','Power, processor and outputs'); b.block('Power in','Two sockets in parallel: the cable goes on to the next kit.'); 
    for _ in range(2): b.J('24 V, 0 V, B3',['+24V_IN','GND','B3_A','B3_B'])
    b.add('F','Device:Fuse','2A',{'1':'+24V_IN','2':'FUSED'},'Littelfuse 0154002.DR or like, 2 A','Fuse:Fuseholder_Littelfuse_Nano2_154x','',True); b.D('SS54','+24V','FUSED','Diode_SMD:D_SMC','Device:D_Schottky','keeps a reversed plug harmless'); b.TVS('SMCJ33A','+24V'); b.CE('100uF 50V','+24V','Panasonic EEE-FK1H101P','Capacitor_SMD:CP_Elec_8x10.5'); b.flag('+24V_IN','GND','+24V'); b.buck33('+24V'); b.flag('+3V3')
    b.block('Processor','Its board program is not written yet; zone_kit.h holds the logic.'); b.c031({'PA9':'PR_TX','PA10':'PR_RX','PA12':'PR_DE','PA2':'B3_TX','PA3':'B3_RX','PA1':'B3_DE','PA0':'LVL','PA4':'AIRP','PA5':'IP_A','PA6':'LEAK','PA7':'V_24','PB0':'FT_K','PB1':'LS_EXC','PB4':'IP_ON','PB5':'AP_ON','PB6':'PR_ON','PB10':'SLOT0','PB11':'SLOT1','PB12':'SLOT2','PB13':'BUTTON','PB14':'LED_G','PB15':'LED_R','PB2':'ST_P','PB7':'ST_A'})
    b.add('SW','Switch:SW_DIP_x03','kit number',{'1':'SLOT0','2':'SLOT1','3':'SLOT2','4':'GND','5':'GND','6':'GND'},'any, 3-way DIP switch','Button_Switch_SMD:SW_DIP_SPSTx03_Slide_6.7x9.18mm_W8.61mm_P2.54mm_LowProfile'); b.add('SW','Switch:SW_Push','reset leak or pump stop',{'1':'BUTTON','2':'GND'},'any, 6x6 mm push button','Button_Switch_SMD:SW_SPST_TL3342')
    for x in('SLOT0','SLOT1','SLOT2','BUTTON'): b.R('10k',x,'+3V3')
    b.R('1k','LED_G','LG1'); b.LED('green','GND','LG1'); b.R('1k','LED_R','LG2'); b.LED('red','GND','LG2'); b.sense('+24V','V_24')
    b.block('Pumps and probe power','The pump\'s current is measured in its return line, 0.75 A gives 1.9 V.'); b.add('U','Driver_FET:ITS716G','ITS716G',{'VBB':'+24V','GND1/2':'GND','GND3/4':'GND','IN1':'IP_ON','IN2':'IP_ON','IN3':'AP_ON','IN4':'PR_ON','OUT1':'IPK_P','OUT2':'IPK_P','OUT3':'APK_P','OUT4':'PR_SW','ST1/2':'ST_P','ST3/4':'ST_A'},'Infineon ITS716GFUMA1 or BTS716GXUMA1','Package_SO:Infineon_PG-DSO-20-32'); b.J('IP-K watering pump, AP-K air pump',['IPK_P','IPK_N','APK_P','GND']); b.D('SS14','IPK_P','GND',sym='Device:D_Schottky'); b.D('S1M','APK_P','GND')
    b.add('U','Amplifier_Current:INA180A2','INA180A2',{'+':'IPK_N','-':'GND','V+':'+3V3','GND':'GND','1':'IP_AMP'},'TI INA180A2IDBVR','Package_TO_SOT_SMD:SOT-23-5'); b.R('0.05 1W','IPK_N','GND','any, 50 mohm 1% 1 W 1206',R12); b.R('1k','IP_AMP','IP_A'); b.C('100nF','IP_A'); b.C('100nF','+3V3'); b.C('100nF 50V','+24V'); b.R('10k','ST_P','+3V3'); b.R('10k','ST_A','+3V3'); b.R('10k','IP_ON','GND'); b.R('10k','AP_ON','GND'); b.R('10k','PR_ON','GND'); b.PF('0.2A 33V','PR_SW','+24V_PR','Littelfuse 1812L020/60 or like'); b.flag('+24V_PR')
    b.sheet('2_sensors','Sensors and data lines'); b.ldo('+24V','+5V','5.0'); b.block('Level and air pressure','Sensors with 0.5 to 4.5 V output.'); b.J('LT-K level, air pressure',['+5V','GND','LVL_IN','+5V','GND','AIR_IN'])
    for a,c in(('LVL_IN','LVL'),('AIR_IN','AIRP')): b.R('10k',a,c); b.R('20k',c,'GND'); b.C('100nF',c)
    b.block('Flow meter FT-K'); b.J('FT-K',['+5V','GND','FTK_P']); b.R('2.2k','FTK_P','+3V3'); b.R('1k','FTK_P','FT_K'); b.C('10nF','FT_K')
    b.loop('LS-K, floor leak sensor','LS_EXC','LEAK','LS-K','LSK_C')
    g,_=b.iso485('Probes AT-Kp and AT-Ke','PR_TX','PR_RX','PR_DE','PR_A','PR_B','+24V_PR','Switched off between measurements.'); b.block('Probe sockets'); b.J('AT-Kp',['+12V_PR_ISO',g,'PR_A','PR_B']); b.J('AT-Ke',['+12V_PR_ISO',g,'PR_A','PR_B'])
    b.rs485('Data line B3 to the machine','B3_TX','B3_RX','B3_DE','B3_LA','B3_LB'); b.PF('0.1A 60V','B3_LA','B3_A','Littelfuse 1812L010/60 or like'); b.PF('0.1A 60V','B3_LB','B3_B','Littelfuse 1812L010/60 or like'); b.TVS('SMAJ12CA','B3_A',fp='Diode_SMD:D_SMA'); b.TVS('SMAJ12CA','B3_B',fp='Diode_SMD:D_SMA')
    return b
ALL=[sp1,plc1,os1,sb1,wb1,lt,ld1,nbk]
