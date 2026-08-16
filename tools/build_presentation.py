from pathlib import Path
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt

ROOT = Path(r"E:\Coding proj\MoodMate\SemiconRestore")
TEMPLATE = Path(r"C:\Users\leden\Downloads\Idea-Submission-Template_Hackathon-2026.pptx")
OUT = Path(r"C:\Users\leden\Downloads\SemiconRestore_KLA_PS01.pptx")

NAVY = RGBColor(7, 18, 32)
PANEL = RGBColor(15, 35, 55)
TEAL = RGBColor(95, 224, 203)
BLUE = RGBColor(63, 151, 255)
WHITE = RGBColor(244, 248, 252)
MUTED = RGBColor(178, 197, 213)
ORANGE = RGBColor(255, 174, 91)


def remove_all_slides(prs):
    for slide_id in list(prs.slides._sldIdLst):
        rel_id = slide_id.rId
        prs.part.drop_rel(rel_id)
        prs.slides._sldIdLst.remove(slide_id)


def rect(slide, x, y, w, h, color=PANEL, radius=True, line=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE if radius else MSO_SHAPE.RECTANGLE,
                                   Inches(x), Inches(y), Inches(w), Inches(h))
    shape.fill.solid(); shape.fill.fore_color.rgb = color
    shape.line.color.rgb = line or color
    return shape


def text(slide, value, x, y, w, h, size=20, color=WHITE, bold=False,
         font="Aptos", align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.clear(); tf.word_wrap = True; tf.vertical_anchor = valign
    p = tf.paragraphs[0]; p.text = value; p.alignment = align
    p.font.name = font; p.font.size = Pt(size); p.font.bold = bold; p.font.color.rgb = color
    return box


def rich_lines(slide, lines, x, y, w, h, size=18, gap=8):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.clear(); tf.word_wrap = True
    for i, (lead, body) in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = 0; p.space_after = Pt(gap); p.font.name = "Aptos"; p.font.size = Pt(size); p.font.color.rgb = WHITE
        r = p.add_run(); r.text = lead; r.font.bold = True; r.font.color.rgb = TEAL
        r = p.add_run(); r.text = body; r.font.color.rgb = WHITE
    return box


def base(prs, number, title, kicker="KLA • PS01"):
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    # Remove cloned template placeholders; master artwork/logos remain intact.
    for inherited in list(slide.shapes):
        element = inherited._element
        element.getparent().remove(element)
    bg = slide.background.fill; bg.solid(); bg.fore_color.rgb = NAVY
    rect(slide, .45, .35, .08, .72, TEAL, False)
    # The official master reserves the complete top banner for partner marks.
    text(slide, title.upper(), .72, 1.08, 11.4, .22, 11, TEAL, True)
    text(slide, f"SEMICON INDIA HACKATHON 2026   •   SEMICONRESTORE", .7, 7.1, 8.8, .22, 9, MUTED)
    text(slide, f"{number:02d}", 12.15, 7.02, .55, .3, 12, TEAL, True, align=PP_ALIGN.RIGHT)
    return slide


def pill(slide, value, x, y, w, color=BLUE):
    s = rect(slide, x, y, w, .38, color, True)
    text(slide, value, x+.08, y+.055, w-.16, .25, 11, NAVY, True, align=PP_ALIGN.CENTER)
    return s


prs = Presentation(TEMPLATE)
remove_all_slides(prs)

# 1 — team
s = base(prs, 1, "SemiconRestore", "TEAM DETAILS")
text(s, "FAST, DETAIL-PRESERVING 2× IMAGE RESTORATION", .72, 1.37, 10.8, .42, 20, TEAL, True)
members = [
    ("RAHUL R", "rahul.ramsraji@gmail.com"),
    ("DINESH T M", "23z320@psgtech.ac.in"),
    ("DAKSHIN KARTHICK S", "dakshinkarthicks@outlook.com"),
]
for i, (name, email) in enumerate(members):
    x = .62 + i * 4.22
    rect(s, x, 2.03, 3.82, 3.95, RGBColor(12, 39, 59), line=[TEAL, BLUE, ORANGE][i])
    text(s, f"0{i+1}", x+.28, 2.34, .55, .28, 14, [TEAL, BLUE, ORANGE][i], True)
    text(s, name, x+.28, 2.87, 3.25, .72, 19, WHITE, True)
    text(s, "ACADEMIC YEAR", x+.28, 3.82, 2.8, .22, 10, MUTED, True)
    text(s, "2026", x+.28, 4.10, 2.8, .34, 17, WHITE, True)
    text(s, "COLLEGE", x+.28, 4.63, 2.8, .22, 10, MUTED, True)
    text(s, "PSG College Of Technology", x+.28, 4.91, 3.18, .42, 14, WHITE, True)
    text(s, "EMAIL", x+.28, 5.43, 2.8, .22, 10, MUTED, True)
    text(s, email, x+.28, 5.69, 3.18, .28, 11, WHITE, True)

# 2 — problem
s = base(prs, 2, "Problem Statement Addressed", "AI-BASED RESTORATION OF DEGRADED IMAGES")
text(s, "Inspection decisions depend on fine structures that degradation can hide.", .72, 1.37, 11.9, .42, 19, MUTED)
labels=[("CLEAN GT","256×256 • [0,1]",TEAL),("DEGRADATION","speckle + Gaussian + ↓2",ORANGE),("NOISY LR","128×128 • may exceed [0,1]",BLUE)]
for i,(a,b,c) in enumerate(labels):
    x=.75+i*4.18; rect(s,x,2.08,3.55,1.28,c); text(s,a,x+.2,2.28,3.15,.28,14,NAVY,True,align=PP_ALIGN.CENTER); text(s,b,x+.2,2.72,3.15,.25,12,NAVY,False,align=PP_ALIGN.CENTER)
    if i<2: text(s,"→",x+3.62,2.38,.48,.4,28,WHITE,True,align=PP_ALIGN.CENTER)
rect(s,.75,3.82,11.75,2.25)
rich_lines(s, [("ALL-IN-ONE  ","A single input may contain multiple degradations in any order."),
               ("GENERALIZATION  ","Test data includes in-distribution and unseen-source images."),
               ("THROUGHPUT  ","End-to-end disk → GPU → disk runtime is benchmarked on NVIDIA H100."),
               ("DATA SIGNAL  ","Out-of-range LR values are retained; clipping happens only at final output.")], .98,4.12,11.3,1.72,16,6)

# 3 — idea
s = base(prs, 3, "Idea Description", "KEY CONCEPT & APPROACH")
text(s, "Restore the measured signal first; learn only the missing detail.", .72, 1.35, 11.8, .48, 23, TEAL, True)
steps=[("01","PRESERVE","Load float32 LR without clipping noise evidence."),("02","RECONSTRUCT","Bicubic branch restores stable low frequencies."),("03","REFINE","Residual channel-attention CNN removes noise."),("04","UPSCALE","PixelShuffle predicts 2× high-frequency correction.")]
for i,(n,h,b) in enumerate(steps):
    x=.72+(i%2)*6.05; y=2.1+(i//2)*1.75
    rect(s,x,y,5.72,1.38); text(s,n,x+.22,y+.2,.6,.34,18,TEAL,True); text(s,h,x+1.0,y+.18,4.35,.3,15,WHITE,True); text(s,b,x+1.0,y+.58,4.35,.55,14,MUTED)
rect(s,.72,5.78,11.77,.68,RGBColor(11,47,66)); text(s,"OUTPUT = clamp( bicubic(LR) + learned_residual(LR), 0, 1 )",1.0,5.95,11.2,.3,18,WHITE,True,align=PP_ALIGN.CENTER)

# 4 — proposed solution
s = base(prs, 4, "Proposed Solution", "ARCHITECTURE • TRAINING • LOSS")
nodes=[("LR .NPY","128²"),("FLOAT LOADER","no clip"),("RCAB × 6","32 ch"),("PIXELSHUFFLE","2×"),("RESTORED","256²")]
for i,(a,b) in enumerate(nodes):
    x=.55+i*2.55; rect(s,x,1.65,2.08,1.05,TEAL if i in (0,4) else PANEL,line=TEAL)
    text(s,a,x+.12,1.88,1.84,.25,12,WHITE if i not in (0,4) else NAVY,True,align=PP_ALIGN.CENTER)
    text(s,b,x+.12,2.22,1.84,.2,10,MUTED if i not in (0,4) else NAVY,align=PP_ALIGN.CENTER)
    if i<4:text(s,"→",x+2.08,1.93,.45,.35,22,BLUE,True,align=PP_ALIGN.CENTER)
rect(s,.72,3.15,5.65,2.85); rect(s,6.65,3.15,5.65,2.85)
text(s,"TRAINING STRATEGY",1.02,3.47,4.95,.3,14,TEAL,True)
rich_lines(s,[("Split  ","Seeded 90/10 paired split"),("Patches  ","48×48 LR → 96×96 GT"),("Augment  ","paired flips + 90° rotations"),("Optimize  ","AdamW + cosine LR + AMP + clipping")],1.02,3.92,5.0,1.75,15,7)
text(s,"MULTI-OBJECTIVE LOSS",6.95,3.47,4.95,.3,14,TEAL,True)
text(s,"L = Charbonnier + 0.15(1 − SSIM) + 0.05 Sobel",6.95,4.0,4.9,.62,18,WHITE,True)
text(s,"Pixel fidelity  •  structural similarity  •  edge preservation",6.95,4.9,4.85,.52,14,MUTED)

# 5 — innovation
s = base(prs, 5, "Innovation & Uniqueness", "WHY THIS DESIGN")
cards=[("SAFE FROM STEP ZERO","Zero-initialized residual head makes the checkpoint an exact, usable bicubic baseline before training."),
       ("NOISE-AWARE INPUT","The loader preserves negative and >1 intensities instead of discarding degradation evidence."),
       ("DETAIL WITHOUT BULK","Channel attention targets useful feature bands; 159,583 parameters keep H100 throughput practical."),
       ("EVALUATOR-FIRST","Folder batching, AMP, TF32, channels-last memory, deterministic naming, and direct .npy output.")]
for i,(h,b) in enumerate(cards):
    x=.72+(i%2)*6.03; y=1.55+(i//2)*2.35
    rect(s,x,y,5.68,1.92,RGBColor(12,39,59),line=BLUE if i%2 else TEAL)
    text(s,h,x+.28,y+.28,5.15,.32,15,TEAL if i%2==0 else BLUE,True)
    text(s,b,x+.28,y+.8,5.08,.82,15,WHITE)
pill(s,"ACCURACY",.75,6.18,2.05,TEAL); pill(s,"GENERALIZATION",3.15,6.18,2.5,BLUE); pill(s,"THROUGHPUT",6.0,6.18,2.3,ORANGE); pill(s,"REPRODUCIBILITY",8.65,6.18,2.85,TEAL)

# 6 — impact/results
s = base(prs, 6, "Impact & Measured Baseline", "QUALITY EVIDENCE")
text(s,"Fixed bicubic baseline • 320 official paired samples • measured locally",.72,1.3,8.8,.3,13,MUTED)
metrics=[("22.911","PSNR dB"),("0.5703","SSIM"),("0.05467","MAE")]
for i,(v,k) in enumerate(metrics):
    x=8.92; y=1.35+i*1.15; rect(s,x,y,3.35,.92,RGBColor(12,39,59),line=TEAL)
    text(s,v,x+.22,y+.15,1.65,.4,24,WHITE,True); text(s,k,x+1.78,y+.25,1.25,.25,12,TEAL,True,align=PP_ALIGN.RIGHT)
s.shapes.add_picture(str(ROOT/'assets'/'baseline_triptych.png'), Inches(.72), Inches(1.78), width=Inches(7.85), height=Inches(2.92))
rect(s,.72,5.02,11.55,1.25)
text(s,"Impact path",1.0,5.28,1.25,.28,13,TEAL,True)
text(s,"cleaner inspection evidence  →  fewer hidden structures  →  faster downstream analysis",2.25,5.25,9.55,.38,17,WHITE,True)
text(s,"The submitted checkpoint starts at this reproducible baseline; learned gains are reported only after held-out validation.",1.0,5.76,10.9,.26,12,MUTED)

# 7 — technology
s = base(prs, 7, "Technology & Feasibility", "IMPLEMENTATION STRATEGY")
cols=[("SOFTWARE",[("Framework","PyTorch 2.4.1"),("Format","float32 .npy / grayscale images"),("Quality","PSNR • SSIM • MAE"),("Tests","pytest smoke coverage")]),
      ("MODEL",[("Network","Residual channel attention"),("Scale","fixed 2× PixelShuffle"),("Size","159,583 parameters"),("Checkpoint","self-describing .pt")]),
      ("DEPLOYMENT",[("Target","NVIDIA H100"),("Acceleration","AMP • TF32 • batching"),("I/O","folder → folder, same names"),("Fallback","CPU-compatible")])]
for i,(h,items) in enumerate(cols):
    x=.62+i*4.22; rect(s,x,1.55,3.82,4.78,RGBColor(12,39,59),line=[TEAL,BLUE,ORANGE][i]); text(s,h,x+.27,1.88,3.25,.3,15,[TEAL,BLUE,ORANGE][i],True)
    yy=2.45
    for k,v in items:
        text(s,k.upper(),x+.28,yy,3.1,.2,10,MUTED,True); text(s,v,x+.28,yy+.25,3.15,.43,15,WHITE,True); yy+=.88
text(s,"Fresh-machine command",.75,6.56,2.0,.22,11,TEAL,True)
text(s,"python infer.py --input-dir TEST --output-dir RESULTS --device cuda --batch-size 64 --amp",2.65,6.48,9.6,.35,13,WHITE,True)

# 8 — prototype
s = base(prs, 8, "Prototype & Demo", "REPRODUCIBLE HANDOFF")
rect(s,.72,1.55,11.75,1.38,RGBColor(11,47,66),line=TEAL)
text(s,"END-TO-END PROTOTYPE",1.03,1.82,3.1,.25,12,TEAL,True)
text(s,"Input folder  →  batched restoration  →  output folder",3.38,1.76,8.2,.42,22,WHITE,True)
text(s,"Standalone evaluator • automatic checkpoint loading • deterministic output names",3.38,2.3,8.2,.25,12,MUTED)
steps=[("1","SET UP ENVIRONMENT","pip install -r requirements.txt"),("2","RUN EVALUATOR","python infer.py --input-dir … --output-dir …"),("3","VERIFY OUTPUT","same filenames • 256×256 • [0,1]")]
for i,(n,h,b) in enumerate(steps):
    x=.72+i*4.05; rect(s,x,3.35,3.72,2.1,PANEL,line=BLUE)
    text(s,n,x+.25,3.67,.55,.42,26,TEAL,True); text(s,h,x+.92,3.7,2.45,.25,14,WHITE,True); text(s,b,x+.28,4.38,3.1,.62,13,MUTED)
rect(s,.72,5.88,11.75,.58,RGBColor(12,39,59)); text(s,"Demonstration: degraded .npy inputs restored to 256×256 outputs in a single run",1.0,6.05,11.15,.24,13,MUTED,align=PP_ALIGN.CENTER)

# 9 — references
s = base(prs, 9, "Research & References", "SCIENTIFIC FOUNDATION")
refs=[
    ("01","Lim et al. — Enhanced Deep Residual Networks for Single Image Super-Resolution, CVPRW 2017."),
    ("02","Zhang et al. — Image Super-Resolution Using Very Deep Residual Channel Attention Networks, ECCV 2018."),
    ("03","Zhang et al. — Designing a Practical Degradation Model for Deep Blind Image Super-Resolution, ICCV 2021."),
    ("04","Zhai et al. — Deep Learning-Based Real-World Image Restoration, IEEE Access 2023."),
    ("05","Wang et al. — Image Quality Assessment: From Error Visibility to Structural Similarity, IEEE TIP 2004."),
]
for i,(n,r) in enumerate(refs):
    y=1.42+i*.92; rect(s,.72,y,.62,.62,TEAL if i%2==0 else BLUE); text(s,n,.72,y+.15,.62,.24,13,NAVY,True,align=PP_ALIGN.CENTER)
    text(s,r,1.57,y+.08,10.75,.5,15,WHITE)
rect(s,.72,6.22,11.55,.5,RGBColor(11,47,66)); text(s,"Dataset & challenge specification: i4c.in/hackathon-2026/  •  Accessed 16 Aug 2026",1.0,6.36,11.0,.2,11,MUTED,align=PP_ALIGN.CENTER)

prs.save(OUT)
print(OUT)
