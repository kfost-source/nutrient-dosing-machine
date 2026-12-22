"""Draws every custom part from its solid file in step/. Run with FreeCAD's Python: python make_drawings.py [number ...]
Writes svg/NDM3-<number>.svg and drawings.json. make_pdf.py turns the sheets into one PDF. Sizes always come from the solids, never typed in."""
import FreeCAD as App, Part, sys, os, json, math, time
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import engine as E
SS='316 stainless steel'; AL='5052-H32 aluminium'; R=dict(ss=7.93,al=2.7,pp=.91,pvc=1.4,pc=1.2,pmma=1.19,hdpe=.95,pe=.94,epdm=1.15,abs=1.05,fr4=1.85,flex=1.6)
TUBE='Rivet-nut holes: check the size against the nut you buy before drilling. Holes stop at the first wall.'
W1='Wall %s mm. Deburr inside and out.'; POW='White polyester powder coat, 60 to 80 um, holes masked'
def cut(s,x,y,shape):
    L=[('112','Base rails','25 x 40 x 2',890,4),('-','Base cross, middle','25 x 40 x 3',390,5),('-','Base cross, ends','25 x 40 x 3',35,10),('101 to 104','Posts','25 x 25 x 2.5',776,4),('105, 106','Shelf rails','25 x 25 x 2.5',690,2),('113','Scale beam','25 x 25 x 2.5',510,1),('107, 108','Cradle rails','25 x 25 x 2.5',690,2),('116','Cradle cross tubes','20 x 15 x 2',510,2),('109, 110','Top rails, folded channel','25 x 25 x 1.5',740,2),('111','Top cross, folded channel','25 x 25 x 1.5',510,2),('115','Caster sleeves','round 14, M8 inside',40,16)]
    s.t(x,y,'Cut list, square to +/-0.5 mm',2.8,b=1); y+=4.6
    for a,h in zip((0,20,74,112,128),('Sheet','Piece','Section','Length','Number')): s.t(x+a,y,h,2.3,c=E.MU)
    for r in L:
        y+=3.7
        for a,v in zip((0,20,74,112,128),r): s.t(x+a,y,v,2.3)
    b=shape.optimalBoundingBox(False,False); q=[]
    for o in shape.Solids:
        c=o.optimalBoundingBox(False,False); d=(c.XLength,c.YLength,c.ZLength)
        if max(d[0],d[1])>14.5: q.append((abs(round(c.ZMin-b.ZMin,1)),abs(round(c.XMin-b.XMin,1)),abs(round(c.YMin-b.YMin,1)),d))
    q.sort(key=lambda t:t[:3]); s.t(12,222,'Where each piece sits: along / across / up from the lower front left corner, then its size',2.8,b=1); n=-(-len(q)//3)
    for i,(z,X,Y,d) in enumerate(q): s.t(12+72*(i//n),227+3.4*(i%n),'%s / %s / %s   %s x %s x %s'%tuple(E.fmt(v) for v in(X,Y,z)+d),2.3)
    return y+7
def P(no,name,qty,mat,rho,fin,notes,**k): return dict(no=no,name=name,qty=qty,mat=mat,rho=rho,fin=fin,notes=notes,k=k)
FN='Passivated after welding'; CELL='Hole places for the scale are assumed: check them on the real one before drilling.'
L=[
P(2,'General arrangement',1,'see the parts',None,'see the parts',['Frame, skins, doors, tray front, handles and control box. The rest is left out for clarity.','Limits: 1,000 mm long, 610 mm wide (24 in door), 1,100 mm high.','This sheet has no casters: the full machine in the 3D model is 1,079.5 mm high.'],table=()),
P(100,'Frame weldment',1,SS+' tube, ASTM A554',R['ss'],FN,['TIG fillet welds all round every joint, throat equal to the thinner wall.','Drill the tubes (sheets 101 to 116) before welding.','Weld on a flat table. Diagonals of each side equal within 1.5 mm.','Undersides of the 16 sleeves flat to each other within 1 mm.','Brackets of sheets 166 and 167 are welded under the rear cradle rail.'],table=(),extra=cut),
]
for no,n in ((101,'Post, front, screen end'),(102,'Post, front, outlet end'),(103,'Post, rear, screen end'),(104,'Post, rear, outlet end')): L.append(P(no,n,1,SS+' tube 25 x 25 x 2.5',R['ss'],FN,[W1%'2.5',TUBE,'The 4.4 mm holes take the tray slides.']))
for no,n in ((105,'Shelf rail, front'),(106,'Shelf rail, rear'),(107,'Cradle rail, front'),(108,'Cradle rail, rear')): L.append(P(no,n,1,SS+' tube 25 x 25 x 2.5',R['ss'],FN,[W1%'2.5',TUBE]))
for no,n,q in ((109,'Top rail, front',1),(110,'Top rail, rear',1),(111,'Top cross',2)): L.append(P(no,n,q,SS+' sheet 1.5 mm, folded',R['ss'],FN,['Folded channel, closed on three sides. Inside bend radius 1.1 mm.',TUBE]))
L+=[P(112,'Base rail',4,SS+' tube 25 x 40 x 2',R['ss'],FN,[W1%'2','The 14 mm holes take the sleeves of sheet 115, welded in at both walls.','The 9 mm holes in the bottom wall take M6 rivet nuts, heads flush, for the ballast plate.','All four rails are the same.']),
P(113,'Scale beam under the mixing tank',1,SS+' tube 25 x 25 x 2.5',R['ss'],FN,['Welded between the shelf rails, straight under the fixed end of the scale.','Without it the shelf would sag about 8 to 18 mm under a full tank.',CELL]),
P(114,'Caster adapter plate',4,SS+' plate 10 mm',R['ss'],'Passivated',['Four countersunk M8 screws into the sleeves. The four 6.8 mm holes are tapped M8 for the caster.','Check the caster holes against the real caster. An 8 mm rubber pad goes between.']),
P(115,'Caster sleeve',16,SS+' bar 14 mm',R['ss'],'Welded into the base rails',['6.8 mm hole tapped M8, at least 25 mm deep from below.']),
P(116,'Cradle cross tube',2,SS+' tube 20 x 15 x 2',R['ss'],FN,['Welded between the cradle rails, top flush with them, between the tanks.','Without these the cradle plate would bend for good under three full tanks.','One 2.6 mm hole in the bottom wall, tapped M3, holds the inside light (board LD-1). Drill it in the left tube only; the right one stays plain.'],rev='C'),
P(117,'Ballast plate',1,'Steel plate 5 mm',7.85,'Dark grey powder coat',['Bolts under the four base rails with 12 M6 screws into rivet nuts (sheet 112).','14 kg, low down: the empty machine then holds 1.25 times the push of the test, instead of 1.07.','Four 12 mm holes let spilled water out.']),
P(120,'Tank shelf',1,AL+' 3 mm',R['al'],'Clear anodised or bare',['Sits on the shelf rails, screwed with M5.','The two 6.6 mm holes go over the scale beam: button head screws from below, a cap screw head would hit the tray rim. '+CELL,'Eight 5.5 mm holes hold the two flow cells from below.','Two 4.3 mm holes near the rear hold the box of scale board WB-1, two M4 x 16 screws from below.'],flat='top',rev='C'),
P(121,'Tank cradle plate',1,AL+' 3 mm',R['al'],'Clear anodised or bare',['Both short edges folded down 20 mm (inside bend radius 3 mm), 30 mm clear of the front and rear.','Notch 34 x 3 mm at the front of each opening for the level strip, counted in the 335 mm.','Corners of the openings: radius about 23 mm. Their edges follow the slope of the tank cone in the STEP file; a straight cut is fine.','The left opening comes up to the fold: cut that side after folding.','Measure the real tanks before cutting: moulded tanks vary by about 2%.','Two 3.3 mm holes at the front hold the ends of the inside light (board LD-1).'],flat='top',at=(.93,),rev='C'),
P(122,'Shelf for acid and small bottles',1,AL+' 3 mm',R['al'],'Epoxy coat, it can get acid drips',['Both long edges folded down 20 mm, 30 mm clear of the front and rear.'],flat='top',at=(.93,)),
P(123,'Weighing plate for the mixing tank',1,AL+' 5 mm',R['al'],'Clear anodised',['Nothing else may touch this plate, or the scale reads wrong.',CELL]),
P(124,'Acid scale plate',1,SS+' plate 4 mm',R['ss'],'Passivated',['Sits on the 10 kg scale. Drill for its screws from the real one.']),
P(130,'Enclosure mounting plate',1,AL+' 3 mm',R['al'],POW,['Skin at the screen end. It also carries the control box, the care cabinet and the shelf of sheet 178.','Three round holes low down take the cable grommets for the looms and the probe boxes.'],flat='right'),
P(131,'Rear skin',1,AL+' 2 mm',R['al'],POW,['18 vent slots, low and high, behind the acid bottle.','Remove burrs on the hose opening.'],flat='front'),
P(132,'Top deck',1,AL+' 3 mm',R['al'],POW,['Smooth the edges of the filler openings, hands go there.','Seven 4.5 mm holes take the wires of the refill lights (sheet 305). The light covers its hole. Smooth both edges, the wires must not chafe.'],flat='top',rev='C'),
P(133,'Outlet panel',1,AL+' 3 mm',R['al'],POW,['The nine outlet holes are for a 1/2 in bulkhead fitting (John Guest PP1216W): check them on the real one.','Number the outlets 1 to 8 and mark the ninth DRAIN.'],flat='right'),
P(134,'Bay divider',1,AL+' 3 mm',R['al'],'Clear anodised or bare',['Rubber edging on both hose openings.','Eight 6.6 mm holes carry the two outlet manifolds with M6 x 45 screws and 2.5 mm spacers.','Eight countersunk M5 screws hold the brackets of sheet 148.'],flat='right'),
P(135,'Front door frame',1,AL+' 9 mm, cut from plate',R['al'],'Dark grey powder coat',['May also be made from three laser-cut 3 mm layers, riveted.'],flat='front',at=(.2,.8)),
P(136,'Front door window',1,'Clear polycarbonate 4 mm, UV stable',R['pc'],'Edges polished',['Never clean it with solvent.'],flat='front'),
P(137,'Service door frame',1,AL+' 9 mm, cut from plate',R['al'],'Dark grey powder coat',['Same build as sheet 135.'],flat='right',at=(.2,.8),table=('right',)),
P(138,'Service door window',1,'Clear polycarbonate 4 mm, UV stable',R['pc'],'Edges polished',['Never clean it with solvent.'],flat='right'),
P(139,'Acid cover',1,AL+' 2 mm',R['al'],POW,['Folded, corners welded. Two hinges at the rear edge, riveted: drill from the real hinge.','The 19.2 mm hole takes the cam lock: file its two flats to match.'],flat='top',at=(.97,)),
P(140,'Drip tray pan, 100 mm deep',1,AL+' 1.5 mm',R['al'],'Epoxy powder coat inside and out',['Welded corners, tested with water for 24 hours.','Must hold 25 L with 10 mm of rim left on a 2 degree slope.','No hole below the water line except the drain: 4 front studs M5 and 6 side studs M4 are welded on.','Place the side studs with the real slides in hand.','Close the rim: no sharp edge at the hands.'],section=('right','x',340)),
P(141,'Drip tray front',1,AL+' 3 mm',R['al'],POW,['Fixed to the pan with four M5 dome nuts on the pan studs, over the spacers of sheet 143.'],table=('front',)),
P(142,'Tray handle',1,SS+' rod 8 mm',R['ss'],'Polished',['Bend radius 11 mm on the centre line. M5 threads in both ends.'],table=()),
P(143,'Tray front spacer',4,SS+' tube 10 x 2.3',R['ss'],'None',['Between the pan and the tray front.']),
P(144,'Tray end stop',2,SS,R['ss'],'None',['Welded to the front posts. Stops the tray about 460 mm out.']),
P(145,'Tray stop lug',2,SS,R['ss'],'None',['Riveted to the moving slide member.']),
P(146,'Handle flange',4,SS+' plate 4 mm',R['ss'],'Polished',['Welded square to the handle ends.']),
P(147,'Handle backing plate',4,SS+' plate 4 mm',R['ss'],'None',['Goes under the top cross, so the handle bolts pull on steel and not on the deck.']),
P(148,'Divider bracket',4,SS+' sheet 2 mm, folded',R['ss'],'None',['M5 screws with nuts through the shelf and the divider. Countersunk on the divider side.']),
P(150,'Push handle, outlet end',1,SS+' tube 25 x 2.5',R['ss'],'Polished',['Bend radius 40 mm on the centre line. Legs 480 mm apart.','Weld on the flanges of sheet 146.'],table=()),
P(151,'Push handle, screen end',1,SS+' tube 25 x 2.5',R['ss'],'Polished',['Bend radius 40 mm on the centre line. Legs 480 mm apart.','Weld on the flanges of sheet 146.','For pushing only: do not lift the full machine by it.'],table=()),
P(152,'Work top mat with rim',1,'EPDM rubber, 60 Shore A',R['epdm'],'None',['Rim keeps drips on the mat. Five openings for the cups.']),
P(153,'Care cabinet body',1,AL+' 1.5 mm',R['al'],POW,['Folded, corners welded. Open side takes the door of sheet 154.','Four M5 screws hold it to the mounting plate of sheet 130.'],section=('front','y',35)),
P(154,'Care cabinet door',1,AL+' 2.5 mm',R['al'],POW,['Two small hinges at the rear edge and a knob: drill from the real ones.']),
P(155,'Sun hood',1,AL+' 3 mm',R['al'],'Dark grey powder coat',['Slides out over the screen. Leave 25 mm of finger room at its edge.']),
P(156,'Back panel of the control box',1,'Galvanised steel 2.5 mm',7.85,'None',['Hole pattern in the corners must be checked against the real enclosure.','Drill the rail and duct holes after a trial layout.']),
P(157,'Care cabinet shelf',2,AL+' 1.5 mm',R['al'],'None',['Rests on two folded clips riveted to the cabinet sides.']),
P(160,'Dry box for the stock pumps, tray',1,AL+' 2 mm',R['al'],POW,['Rear and four sides folded, corners seam welded. Rim round the open front: 31 mm at the top, 13 mm elsewhere. The lid of sheet 180 closes it.','Rim: 6.8 mm holes take M4 sealing rivet nuts. Check the hole size against the nut you buy.','Rear: four 5.4 mm holes take blind M3 x 8 standoffs, pressed in before painting, so no hole goes through. They carry board SB-1, plugs P-01 to B1 at the bottom. Tilt the board in, top edge first; use a ball-end key for the two upper screws.','The two 5.5 mm holes at the rear take the hanger plates of sheet 179, with a sealing washer.','50 mm hole in the end: membrane grommet for up to 12 cables, 60 mm outside. Let every cable hang below the grommet before it goes in.','Test with the lid on: no water inside after a spray test.'],flat='front',at=(.99,),rev='D'),
P(161,'Dry box for the small pumps',1,AL+' 2 mm',R['al'],POW,['Folded and seam welded all round. The pumps close the four openings, each with a flat gasket.','25 mm hole: membrane grommet for four motor cables, 32 mm outside.'],flat='right',at=(.99,),rev='D'),
P(162,'Calibration cup',5,'Polypropylene, five colours',R['pp'],'Moulded or turned',['Marks: pH 4, pH 7, EC, RINSE, STORE.'],section=('front','y',26),table=()),
P(163,'Hanger for the stock pump box',2,SS+' tube 30 x 18, or folded',R['ss'],'None',['One M5 screw through the box, the hanger and the cradle plate, with a sealing washer in the box.']),
P(164,'Hanger for the small pump box',2,SS+' tube 30 x 24, or folded',R['ss'],'None',['One M5 screw as on sheet 163.']),
P(165,'Rack for the water pump',1,AL+' 2 mm, folded',R['al'],POW,['Four M5 screws into the shelf. Rubber feet of the pump screw onto the top: drill from the real pump.']),
P(166,'Bracket for air pump 1',1,SS+' sheet 2 mm',R['ss'],'None',['Welded under the rear cradle rail. Drill for the pump from the real one.']),
P(167,'Bracket for air pumps 2 and 3',1,SS+' sheet 2 mm',R['ss'],'None',['Welded under the rear cradle rail. Drill for the pumps from the real ones.']),
P(168,'Tray for the wall adapter',1,AL+' 2 mm, folded',R['al'],POW,['Slots let warm air out. Two rubber straps hold the adapter.'],flat='top',at=(.05,)),
P(169,'Side bracket for the converter',1,'Galvanised steel 2 mm, folded',7.85,'None',['Turns the converter sideways, because the box is too shallow for it on the rail.','Drill from the real converter.']),
P(170,'Filler plate, tank A',1,'Polypropylene, green',R['pp'],'Moulded or 3D printed',['Opening shape fits only the A pack.'],flat='top'),
P(171,'Filler plate, tank B',1,'Polypropylene, blue',R['pp'],'Moulded or 3D printed',['Opening shape fits only the B pack.'],flat='top'),
P(172,'Filler plate, tank C',1,'Polypropylene, orange',R['pp'],'Moulded or 3D printed',['Opening shape fits only the C pack.'],flat='top'),
P(173,'Filler collar',3,'Polypropylene, one in each tank colour',R['pp'],'Cut from sheet',['Glued round the deck openings.','Notch at the front for the refill light (sheet 305), 0.5 mm of air all round: 33 mm wide, its flat 89.6 mm from the center of the ring. Outside diameter elsewhere 181 mm.','Glue the collar first, then the light.'],rev='C'),
P(174,'Standoff for the control box',4,SS+' bar 18 mm',R['ss'],'None',['Keeps the box 17 mm off the plate, so air passes behind.']),
P(175,'Recess cup for the stop button',1,'Polypropylene, yellow',R['pp'],'Moulded or turned',['Sinks the stop button, or the machine would be longer than 1,000 mm.'],section=('front','y',53)),
P(176,'Tray for the probe boxes',1,AL+' 1.5 mm, folded',R['al'],POW,['Sits on the rear base rails at the screen end. Eight rubber pads carry four probe boxes.','Slots drain spilled water. Fix with two blind rivets into the rail, drilled when fitted.'],flat='top',at=(.03,)),
P(177,'Splash cover for the probe boxes',1,AL+' 1.5 mm, folded',R['al'],POW,['Lifts off: hold it with hook-and-loop tape.','Open toward the front and the sides, so the boxes stay cool and can be reached.'],flat='top',at=(.03,)),
P(178,'Shelf for the fifth probe box',1,AL+' 1.8 mm, folded',R['al'],POW,['2 mm sheet may be used. Two M5 screws into the mounting plate of sheet 130.','Slots let warm air from the wall adapter pass. Two rubber straps hold the box.'],flat='top',at=(.03,)),
P(179,'Hanger plate for the dosing manifold',2,SS+' sheet 2 mm',R['ss'],'None',['Bolts to the back of the stock pump box and carries manifold MX-01 with an M4 x 45 screw and a 5 mm spacer.']),
P(180,'Dry box for the stock pumps, lid',1,AL+' 2 mm',R['al'],POW,['Carries the three stock pumps, each with a flat gasket. Goes on the tray of sheet 160 with 12 button head M4 x 12 screws and sealing washers.','Gasket to the tray: closed-cell EPDM foam 2 mm, 13 mm wide all round, 10 mm holes at the screws. It ends about 1.5 mm thick. The lid is 18 mm lower than the tray, so it comes out under the frame rail.','To reach the board: undo the 12 screws and pull the lid forward with the pumps on it. The motor cables unplug from the board.'],flat='front',rev='D'),
P(201,'Dosing manifold MX-01',1,'PVC-U bar, drinking-water grade',R['pvc'],'As machined, all burrs out',['End ports: 3/8 in NPT, tap drill 14.5 mm. Side ports: 1/8 in NPT, tap drill 8.4 mm, 7 mm deep: finish with a bottoming tap.','From the inlet: acid, A, B, EC, C. Acid goes first and A never sits next to acid stock.','Each side port narrows to 3.2 mm, so little stock hangs in it.','PTFE tape on the threads, hand tight and one turn.'],section=('front','y',16)),
P(202,'Outlet manifold MF-01, lower',1,'PVC-U bar, drinking-water grade',R['pvc'],'As machined, all burrs out',['Valve and end ports 1/2 in NPT, tap drill 18 mm. Top port 3/8 in NPT, tap drill 14.5 mm, to the upper manifold.','105 mm from valve to valve. Plug both ends.','Test at 6 bar with water for 10 minutes.'],section=('top','z',20)),
P(203,'Flow cell FC-01',1,'Clear acrylic (PMMA) block',R['pmma'],'Bore polished',['pH ports: 3/4 in NPT, drilled 23.4 mm. EC port: 1/2 in NPT, drilled 18 mm. Ends: 3/8 in NPT, drilled 14.5 mm.','pH pockets end 21 mm below the flow axis, so the probes stay wet after draining.','Check that the real probe body slides through its hole before cutting.','Anneal after machining, or acrylic can crack.'],section=('front','y',29)),
P(204,'Outlet cell OC-01',1,'Clear acrylic (PMMA) block',R['pmma'],'Bore polished',['pH port: 3/4 in NPT, drilled 23.4 mm. EC port: 1/2 in NPT, drilled 18 mm. Ends: 3/8 in NPT, drilled 14.5 mm.','Same pocket and probe rules as sheet 203. Anneal after machining.'],section=('front','y',27)),
P(205,'Water tank TK-W',1,'Polypropylene sheet 3 mm, welded',R['pp'],'Inside smooth',['Overflow slot: its lower edge sets the air gap. Never block it.','Water enters at least 25 mm above the slot, through free air.','Outlet hole takes a 1/2 in bulkhead fitting.'],section=('front','y',37.5)),
P(206,'Rinse ball',1,'Polypropylene',R['pp'],'Moulded or turned in two halves and welded',['24 holes of 1.2 mm on three rings. Stem fits a 1/2 in push-in fitting.'],section=('front','y',.05),table=()),
P(207,'Wand with spring trigger valve',1,'Polypropylene',R['pp'],'Moulded in two halves',['Spout 14 mm: must fit all three filler shapes.','The bore takes a spring valve cartridge that closes when the trigger is let go.','Prototype: use a bought spray valve with this spout.'],section=('front','y',.05),table=()),
P(208,'Outlet manifold MF-01, upper',1,'PVC-U bar, drinking-water grade',R['pvc'],'As machined, all burrs out',['As sheet 202, but the 3/8 in port is below and a 1/4 in NPT port (tap drill 11.1 mm) on top takes the pressure switch.','Four crop valves and SV-01. Plug both ends.','Test at 6 bar with water for 10 minutes.'],section=('top','z',20)),
P(211,'Bottle, 1 L',3,'HDPE, blow moulded',R['hdpe'],'None',['For pH up, EC and spare. Each cap has its own key shape and colour.','Wall 1.6 to 2.4 mm. Neck thread to suit the cap, about 47 mm across.'],section=('front','y',44),table=()),
P(212,'Cup under a 1 L bottle',3,'Polypropylene',R['pp'],'Moulded',['Catches drips from the coupler.'],section=('front','y',50),table=()),
P(213,'Acid bottle, 4.4 L',1,'HDPE, blow moulded',R['hdpe'],'Red cap, acid label on two sides',['Must hold 1 N sulfuric acid for 90 days without change (soak test).','Weighs less than 5 kg full.'],section=('right','x',68),table=()),
P(301,'Level strip, stock tanks',3,'Flexible circuit, polyimide, 0.5 mm with tape',R['flex'],'Covered copper',['Strip 30 mm wide, head 46 x 34 mm. Copper, parts and print: electronics/LT_level_strip. The block on the head is the room its parts need.','At least 0.1 mm of film between the two copper layers. Stiffener under the head: FR-4 0.8 mm.','Head at the top, seen from the front to the right of the strip. The strip follows the front wall and the cone of the tank; do not crease it.','Try it on the real black tank wall before making more.'],table=(),rev='D'),
P(302,'Leak sensor for the tray',1,'Polypropylene block, two 316 M5 screws',R['pp'],'None',['A 47 kilo-ohm resistor across the two screws, potted at the sensor end, shows a cut wire.','Screw heads stand 2 mm above the tray floor. Bond it down: no hole in the tray.'],rev='C'),
P(303,'Light board',1,'FR-4 circuit board 1.6 mm',R['fr4'],'White solder mask, clear coat',['Inside light, and the plugs of the seven refill lights of sheet 305.','Outline only. Copper, parts and print: electronics/LD-1_light_board. Tallest part 9.2 mm.','Three M3 screws hold it: both ends into the cradle plate (sheet 121), and the hole 176 mm from the plug end into the left cradle cross tube (sheet 116). The hole at 344 mm stays empty.'],rev='E'),
P(304,'Level strip, water tank',1,'Flexible circuit, polyimide, 0.5 mm with tape',R['flex'],'Covered copper',['Strip 30 mm wide, head 46 x 34 mm. Copper, parts and print: electronics/LT-W_level_strip_short. Same circuit and head as sheet 301.','Do not make it by cutting the long strip: its lowest plate would be lost.','Sits on the rear face of the water tank, head at the top. 7 mm of room to the rear skin.'],table=(),rev='A'),
P(305,'Refill light',7,'FR-4 circuit board 1.6 mm, clear resin',R['fr4'],'White solder mask, potted in clear epoxy or polyurethane',['Copper, parts and print: electronics/LR-1_refill_light.','Two wires, soldered from below, go through a 4.5 mm hole in the deck that the light covers. Bond the light down all round so no water gets in.'],rev='A'),
]
if __name__=='__main__':
    want=[int(a) for a in sys.argv[1:]]; os.makedirs(H+'/svg',exist_ok=True); J=H+'/drawings.json'; rec=json.load(open(J)) if os.path.exists(J) else {}
    for i,p in enumerate(L):
        if want and p['no'] not in want: continue
        n='NDM3-%03d'%p['no']; f=H+'/step/NDM3-%d.step'%p['no']; s=Part.Shape(); s.read(f); m=s.Volume/1e6*p['rho'] if p['rho'] else None
        try: sh,info=E.draw(s,n,p['name'],p['qty'],p['mat'],p['fin'],'%.2f kg each'%m if m else 'see the 3D model',p['notes'],page='%d of %d'%(i+2,len(L)+1),**p['k'])
        except Exception as e:
            import traceback; print(n,'FAILED',repr(e)); traceback.print_exc(); continue
        open(H+'/svg/'+n+'.svg','w').write(sh.svg()); info.update(name=p['name'],qty=p['qty'],material=p['mat'],finish=p['fin'],mass_kg=round(m,3) if m else None); rec[n]=info; print(n,p['name'],info['size'],E.SN.get(info['scale']),flush=True)
    if want and os.path.exists(J): time.sleep(0); old=json.load(open(J)); old.update({k:v for k,v in rec.items() if int(k[5:]) in want}); rec=old
    json.dump(dict(sorted(rec.items())),open(J,'w'),indent=1)
