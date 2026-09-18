"""Check the partial power/ground, clock, RMII, USB and Ethernet MDI layout using uv + KiCad Python."""
from pathlib import Path
from collections import defaultdict
import json
import pcbnew as k

base=Path(__file__).resolve().parent
b=k.LoadBoard(str(base/'ping-pong.kicad_pcb'))
drc=json.loads((base/'placement-drc.json').read_text())
assert not drc['schematic_parity']
assert len(drc['violations'])==1 and drc['violations'][0]['type']=='lib_footprint_mismatch'
assert any('J1' in x['description'] for x in drc['violations'][0]['items'])
assert not json.loads((base/'ping-pong.kicad_pro').read_text())['board']['design_settings']['drc_exclusions']
clock={'HSE_IN','HSE_OUT','OSC25_OUT','PHY_CLK25'}
rmii={'RMII_REF_CLK','RMII_TX_EN','RMII_TXD0','RMII_TXD1','RMII_RXD0','RMII_RXD1','RMII_CRS_DV','RMII_MDC','RMII_MDIO',
      'PHY_REF_CLK','PHY_TX_EN','PHY_TXD0','PHY_TXD1','PHY_RXD0','PHY_RXD1','PHY_CRS_DV','PHY_MDC','PHY_MDIO'}
usb={'USB_N','USB_P','USB_CONN_N','USB_CONN_P'}
mdi={'MDI_RX_P','MDI_RX_N','MDI_TX_P','MDI_TX_N'}
allowed=clock|rmii|usb|mdi|{'GND','VBUS','+3V3','+3V3_PHY','VDDA','VCAP1','VCAP2','VDDCR','+3V3_ETH_A','PHY_RESET_N','PHY_RBIAS','PHYAD0','PHY_LED1','PHY_LED2','PHY_BUS_OE_N','PHY_PWR_EN','GREEN_K','YELLOW_K'}
required=allowed.copy()
allowed |= {p.GetNetname().rsplit('/',1)[-1] for f in b.GetFootprints() for p in f.Pads() if p.GetNetname() and not p.GetNetname().startswith('unconnected-')}
lengths=defaultdict(float);vias=defaultdict(int); thermal=set()
for t in b.GetTracks():
    name=t.GetNetname().rsplit('/',1)[-1]
    assert name in allowed,(name,'Unexpected routed net in partial layout')
    if t.Type()==k.PCB_VIA_T:
        assert abs(k.ToMM(t.GetWidth(k.F_Cu))-.6)<1e-6
        assert abs(k.ToMM(t.GetDrill())-.3)<1e-6
        assert t.TopLayer()==k.F_Cu and t.BottomLayer()==k.B_Cu
        vias[name]+=1
        if name=='GND':thermal.add((round(k.ToMM(t.GetPosition().x),3),round(k.ToMM(t.GetPosition().y),3)))
    else:
        assert t.GetLayer() in [k.F_Cu,k.B_Cu]
        lengths[name]+=k.ToMM(t.GetLength())
        if name in mdi:assert abs(k.ToMM(t.GetWidth())-.1321)<1e-6
        if name in usb:assert abs(k.ToMM(t.GetWidth())-.1356)<1e-6
        if name in clock|rmii:assert abs(k.ToMM(t.GetWidth())-.15)<1e-6
assert required<=set(lengths)
assert vias['GND']>=8 and vias['HSE_IN']==1 and vias['HSE_OUT']==1,dict(vias)
assert {(x,y) for x in [28.55,29.45] for y in [101.25,104.75]}<=thermal
assert lengths['OSC25_OUT']+lengths['PHY_CLK25']<6.1
for name in clock|rmii|usb|mdi|{'VBUS','+3V3','+3V3_PHY','VDDA','VCAP1','VCAP2','VDDCR','+3V3_ETH_A','PHY_RESET_N','PHY_RBIAS','PHYAD0','PHY_LED1','PHY_LED2','PHY_BUS_OE_N','PHY_PWR_EN','GREEN_K','YELLOW_K'}:
    assert not any(('/'+name+']') in i['description'] for u in drc['unconnected_items'] for i in u['items']),name
zones=[z for z in b.Zones() if not z.GetIsRuleArea()]
assert len(zones)==8 and {z.GetLayer() for z in zones}=={k.F_Cu,k.B_Cu,k.In1_Cu,k.In2_Cu}
for z in zones:
    assert z.GetFilledPolysList(z.GetLayer()).OutlineCount()>0
assert sum(z.GetNetname()=='/GND' for z in zones)==4
assert {(z.GetNetname(),z.GetLayer()) for z in zones if z.GetNetname()!='/GND'}=={('/+3V3',k.F_Cu),('/+3V3_PHY',k.B_Cu),('/VBUS',k.B_Cu),('/+3V3_ETH_A',k.B_Cu)}
assert len(drc['unconnected_items'])==3,'Update current routing status after rerunning DRC'
assert all(any(n in i['description'] for n in ['/GPIO_PA3]', '/GPIO_PC2]', '/CC2]']) for u in drc['unconnected_items'] for i in u['items']), 'Unexpected unfinished net'
print(json.dumps({'status':'partial routing checks passed; board incomplete',
    'planar_copper_lengths_mm':{n:round(v,3) for n,v in sorted(lengths.items())},
    'vias':dict(vias),'filled_zones':len(zones),
    'unconnected_items':len(drc['unconnected_items']),
    'limitations':['GPIO_PA3, GPIO_PC2 and USB CC2 incomplete',
                   'Timing, crystal startup, impedance and thermal performance unqualified']},indent=2))
