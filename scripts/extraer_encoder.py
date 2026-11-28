"""Características de encoder para la estructura de la colección (F-50). Escribe solo en data/interim/encoder/."""
import sys, time
from pathlib import Path
import numpy as np, pandas as pd, cv2, torch, torch.nn as nn
from PIL import Image
RAIZ = Path(r"D:\phenotyping clitoria"); sys.path.insert(0, str(RAIZ / "scripts")); import recalcular_flores as rcf
OUT = RAIZ / "data" / "interim" / "encoder"; IMG = OUT / "imagenes"
if OUT.exists() and any(OUT.iterdir()): sys.exit(f"Ya existe {OUT} con contenido; no se sobrescribe")
IMG.mkdir(parents=True, exist_ok=True); LOG = open(OUT / "registro.txt", "w", encoding="utf-8")
def L(m): print(m, flush=True); LOG.write(m + "\n"); LOG.flush()
torch.manual_seed(2026); np.random.seed(2026); torch.set_num_threads(12)
D_C = RAIZ / "data" / "interim" / "cache_flores"; D_M = RAIZ / "data" / "interim" / "mascaras_metodos"; MET = ["clasico", "rf", "unet", "sam"]
TA = RAIZ / "results" / "tables" / "articulo"
corr = pd.read_csv(TA / "3.0-jep-descriptores-metodo" / "correspondencia_revisada.csv")
ext = pd.read_csv(TA / "3.1-jep-tamano-calibrador" / "pedunculo_extremo.csv").set_index("foto")
pxmm = pd.read_csv(RAIZ / "results" / "tables" / "rasgos_flores.csv").set_index("archivo_original")["px_por_mm"]
cal, rc = rcf.cal, rcf.rc; FAC = cal.a_lineal(cal.REFERENCIA[rc.IDX_GRIS]); LADO_MM, LADO_PX = 96.0, 224

def preparar(f):
    vis = cv2.cvtColor(cv2.imread(str(D_C / "vis" / f"{f[:-4]}.png")), cv2.COLOR_BGR2RGB)
    lin = cv2.imread(str(D_C / "lin16" / f"{f[:-4]}.png"), cv2.IMREAD_UNCHANGED)[:, :, ::-1].astype(np.float64) / 65535.0
    g, _ = rc.gris_observado(lin, vis)
    cons = np.sum([np.array(Image.open(D_M / c / f"{f[:-4]}.png")) > 0 for c in MET], axis=0) >= 3
    img = np.full(vis.shape, 128, np.uint8)
    img[cons] = np.clip(cal.a_srgb(np.clip((lin[cons] * (FAC / np.maximum(g, 1e-9))) @ rc.MATRIZ, 0, None)), 0, 255).astype(np.uint8)
    ys, xs = np.nonzero(cons); cen = np.array([xs.mean(), ys.mean()]); x0, y0 = ext.at[f, "x"], ext.at[f, "y"]
    if np.isnan(x0): phi, nota = 0.0, "sin extremo: sin giro"
    else:
        v = np.array([x0, y0]) - cen; phi, nota = np.pi / 2 - np.arctan2(v[1], v[0]), ""
    s = LADO_PX / (LADO_MM * pxmm[f]); R = np.array([[np.cos(phi), -np.sin(phi)], [np.sin(phi), np.cos(phi)]]) * s
    t = np.array([LADO_PX / 2, LADO_PX / 2]) - R @ cen; M = np.hstack([R, t[:, None]])
    out = cv2.warpAffine(img, M, (LADO_PX, LADO_PX), flags=cv2.INTER_AREA, borderValue=(128, 128, 128))
    Image.fromarray(out).save(IMG / f"{f[:-4]}.png"); return out, nota, float(np.degrees(phi))

t0 = time.time(); imgs, filas = [], []
for k, r in enumerate(corr.itertuples()):
    try:
        im, nota, ang = preparar(r.foto); imgs.append(im)
        filas.append({"foto": r.foto, "accesion": r.accesion, "flor": r.flor, "orden_en_flor": r.orden_en_flor, "giro_grados": ang, "nota": nota})
    except Exception as e:
        L(f"ERROR {r.foto}: {e}")
    if k % 100 == 0: L(f"preparadas {k} fotos · {time.time() - t0:.0f} s")
idx = pd.DataFrame(filas); idx.to_csv(OUT / "indice.csv", index=False, encoding="utf-8"); X = np.stack(imgs)
L(f"imágenes: {X.shape} en {time.time() - t0:.0f} s")

from torchvision.models import resnet50, ResNet50_Weights, mobilenet_v2, MobileNet_V2_Weights
media, de = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1), torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
for nombre, modelo in (("resnet50", resnet50(weights=ResNet50_Weights.IMAGENET1K_V2)), ("mobilenetv2", mobilenet_v2(weights=MobileNet_V2_Weights.IMAGENET1K_V2))):
    if nombre == "resnet50": modelo.fc = nn.Identity()
    else: modelo.classifier = nn.Identity()
    modelo.eval(); feats = []; t1 = time.time()
    with torch.no_grad():
        for i in range(0, len(X), 16):
            b = torch.from_numpy(X[i:i + 16]).permute(0, 3, 1, 2).float() / 255.0; feats.append(modelo((b - media) / de).numpy())
    F = np.vstack(feats); np.save(OUT / f"feats_{nombre}.npy", F); L(f"{nombre}: {F.shape} en {time.time() - t1:.0f} s")

class AE(nn.Module):
    def __init__(s, z=64):
        super().__init__()
        s.enc = nn.Sequential(nn.Conv2d(3, 32, 4, 2, 1), nn.ReLU(), nn.Conv2d(32, 64, 4, 2, 1), nn.ReLU(), nn.Conv2d(64, 128, 4, 2, 1), nn.ReLU(),
                              nn.Conv2d(128, 256, 4, 2, 1), nn.ReLU(), nn.Flatten(), nn.Linear(256 * 8 * 8, z))
        s.dec_in = nn.Linear(z, 256 * 8 * 8)
        s.dec = nn.Sequential(nn.ConvTranspose2d(256, 128, 4, 2, 1), nn.ReLU(), nn.ConvTranspose2d(128, 64, 4, 2, 1), nn.ReLU(),
                              nn.ConvTranspose2d(64, 32, 4, 2, 1), nn.ReLU(), nn.ConvTranspose2d(32, 3, 4, 2, 1), nn.Sigmoid())
    def forward(s, x): z = s.enc(x); return s.dec(s.dec_in(z).view(-1, 256, 8, 8)), z
X128 = torch.from_numpy(np.stack([cv2.resize(x, (128, 128), interpolation=cv2.INTER_AREA) for x in X])).permute(0, 3, 1, 2).float() / 255.0
accs = idx["accesion"].unique(); rng = np.random.default_rng(2026); val_acc = set(rng.choice(accs, int(round(0.1 * len(accs))), replace=False))
es_val = idx["accesion"].isin(val_acc).to_numpy(); Xtr, Xva = X128[~es_val], X128[es_val]
ae = AE(); opt = torch.optim.Adam(ae.parameters(), lr=1e-3); mse = nn.MSELoss(); mejor, t2 = np.inf, time.time()
for ep in range(1, 81):
    ae.train(); perm = torch.randperm(len(Xtr)); tot = 0.0
    for i in range(0, len(Xtr), 32):
        b = Xtr[perm[i:i + 32]]
        if torch.rand(1) < 0.5: b = torch.flip(b, dims=[3])
        opt.zero_grad(); rec, _ = ae(b); l = mse(rec, b); l.backward(); opt.step(); tot += l.item() * len(b)
    ae.eval()
    with torch.no_grad(): lv = mse(ae(Xva)[0], Xva).item()
    if lv < mejor: mejor = lv; torch.save(ae.state_dict(), OUT / "autoencoder_mejor.pt")
    L(f"época {ep}: pérdida entrenamiento {tot / len(Xtr):.5f} · validación {lv:.5f} · {time.time() - t2:.0f} s")
ae.load_state_dict(torch.load(OUT / "autoencoder_mejor.pt")); ae.eval()
with torch.no_grad(): Z = np.vstack([ae(X128[i:i + 64])[1].numpy() for i in range(0, len(X128), 64)]); rec = ae(X128[:8])[0]
np.save(OUT / "feats_autoencoder.npy", Z)
fila = lambda T: np.hstack([(t.permute(1, 2, 0).numpy() * 255).astype(np.uint8) for t in T])
Image.fromarray(np.vstack([fila(X128[:8]), fila(rec)])).save(OUT / "autoencoder_reconstruccion.png")
L(f"autoencoder: {Z.shape}; mejor pérdida de validación {mejor:.5f} | TOTAL {time.time() - t0:.0f} s | FIN")