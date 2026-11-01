"""Figure 2: corpus flow diagram."""
import os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
plt.rcParams.update({'font.family':'Liberation Sans','svg.fonttype':'none','pdf.fonttype':42,'ps.fonttype':42})
fig,ax=plt.subplots(figsize=(13,12)); ax.set_xlim(0,130); ax.set_ylim(0,115); ax.axis('off')
BL='#1D4E89'; GR='#6B7280'; OR='#C2410C'
def box(x,y,w,h,txt,ec=GR,fc='#F3F4F6',bold=False,fs=13):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.4,rounding_size=1.2',ec=ec,fc=fc,lw=2))
    ax.text(x+w/2,y+h/2,txt,ha='center',va='center',fontsize=fs,weight='bold' if bold else 'normal',color='#1F2937',linespacing=1.45)
def arr(x1,y1,x2,y2,c=GR): ax.annotate('',xy=(x2,y2),xytext=(x1,y1),arrowprops=dict(arrowstyle='-|>',color=c,lw=2,mutation_scale=18))
def lab(y,t): ax.text(1,y,t,fontsize=12.5,style='italic',color=GR,va='center')
lab(110,'Identification'); box(10,99,42,8,'Web of Science Core Collection\nn = 293',BL,'#EEF4FB'); box(72,99,42,8,'Scopus\nn = 215',BL,'#EEF4FB')
box(30,85,50,7,'Records imported into BibFusion\nn = 508'); arr(31,98.5,48,92.5); arr(93,98.5,63,92.5)
box(92,84,32,9,'WoS–Scopus duplicates\nmerged by BibFusion\nn = 132',OR,'#FDF1EA',fs=11); arr(80.5,88.5,91.5,88.5,OR)
lab(78,'Integration'); box(20,68,70,9,'Unique documents after merging\nn = 376\nboth = 132 · WoS only = 161 · Scopus only = 83',fs=12.5); arr(55,84.5,55,77.5)
lab(60,'Audit'); box(76,55,48,11,'Excluded (n = 10)\n• Probable duplicates without DOI: 2\n• Final year 2026 (early access): 7\n• Retracted publication: 1',OR,'#FDF1EA',fs=11.5)
arr(55,67.5,55,50.5); arr(55,60.5,75.5,60.5,OR)
box(35,44,40,6,'Records screened\nn = 366')
lab(42,'Topical\nscreening'); box(72,20,52,19,'Excluded as off-topic (n = 265)\n• WOM not a central topic: 166\n• No entrepreneurial/SME context: 59\n• Outside the study topic: 24\n• Reviews used only as data: 15\n• Editorial digest without authors: 1',OR,'#FDF1EA',fs=11.5)
arr(55,43.5,55,14.5); arr(55,29.5,71.5,29.5,OR)
lab(9,'Inclusion'); box(25,2,60,11,'Final analytical corpus\nn = 101 documents (2015–2025)\n396 author identifiers (BibFusion)',BL,'#DCE7F5',bold=True,fs=14)
base=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'figures','Figure_2_corpus_flow')
for ext in ('.png','.svg','.pdf','.eps'): plt.savefig(base+ext,dpi=300,bbox_inches='tight',facecolor='white')
from PIL import Image
Image.open(base+'.png').convert('RGB').save(base+'.tif',dpi=(300,300),compression='tiff_lzw')
