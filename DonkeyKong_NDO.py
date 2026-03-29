# ============================================================
# Trinôme  : Sami, Raphaël, Quentin
# Projet   : NSI – Jeu Donkey Kong  (V1 simplifiée)
# Classe   : 103  |  Année : 2025-2026
# Description : Version simplifiée basée sur les sprites et la
#               physique du projet original (pentes, échelles).
#               Supprimé : animation d'intro, multi-niveaux,
#               animations complexes DK/Mario.
# ============================================================

import pygame, sys, os, random
from pygame.locals import *

pygame.init()

# ─────────────────────────────────────────────────────────────
# Fenêtre
# ─────────────────────────────────────────────────────────────
LARGEUR, HAUTEUR = 800, 800
ecran   = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("Donkey Kong – NSI 2025/2026")
horloge = pygame.time.Clock()
police  = pygame.font.SysFont("monospace", 24, bold=True)
petite  = pygame.font.SysFont("monospace", 18)

NOIR  = (0,   0,   0)
BLANC = (255, 255, 255)
JAUNE = (255, 255,   0)
GRIS  = (130, 130, 130)

# ─────────────────────────────────────────────────────────────
# Chargement des images (depuis le dossier DonkeyKong)
# ─────────────────────────────────────────────────────────────
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                      '..', 'DonkeyKong')

def charger(f):
    return pygame.image.load(os.path.join(ASSETS, f))

# Écrans
imgTitre    = charger("title-screen.png")
imgGameOver = charger("game-over-screen.png")
imgVictoire = charger("win-screen.png")

# Décor
imgNiveau = charger("level.png")
pileTon   = charger("barrel-stack.png")

# Mario  – un sprite par état, pas d'animation
mGauche   = charger("mario-left.png")
mDroite   = charger("mario-right.png")
mEchelle  = charger("marioClimb1.png")
mMort     = charger("dead.png")

# DK – un seul sprite
dkFace    = charger("dkForward.png")

# Pauline – un seul sprite
pauline   = charger("pauline-help.png")

# Tonneaux – 4 frames pour l'animation de rotation
seqTon = [charger("barrel1.png"), charger("barrel2.png"),
          charger("barrel3.png"), charger("barrel4.png")]

# Vies et HUD
imgVie    = charger("mario-life.png")
imgCurseur = charger("select-icon.png")

# Chiffres blancs pour l'affichage du score (white0.png … white9.png)
chiffresBlancs = [charger(f"white{i}.png") for i in range(10)]

# ─────────────────────────────────────────────────────────────
# Constantes de physique (identiques à l'original)
# ─────────────────────────────────────────────────────────────
pentesX     = [100, 140, 190, 240, 280, 330, 380,
               430, 480, 530, 570, 620, 670, 720]

echX1 = [295, 605, 295, 345, 345, 150, 245, 385,
         600, 600, 245, 150, 265, 265, 315, 555, 555, 600, 440, 320]
echX2 = [305, 610, 310, 350, 350, 160, 255, 400,
         610, 610, 255, 160, 280, 280, 325, 565, 565, 610, 450, 335]
echY1 = [710, 635, 617, 610, 526, 538, 522, 423,
         506, 435, 414, 338, 409, 332, 309, 314, 417, 241, 154, 232]
echY2 = [720, 705, 657, 620, 571, 608, 532, 523,
         511, 475, 464, 408, 414, 382, 329, 369, 432, 311, 232, 272]
echHautOk = [False, True, True, False, True, True, False, True,
             False, True, True, True, False, True, False, True,
             False, True, True, True]
echBasOk  = [True, True, False, True, False, True, True, True,
             True, False, False, True, True, False, True, False,
             True, True, True, False]

bornGaucheY = [541, 341]
bornDroiteY = [638, 438, 244]


# ════════════════════════════════════════════════════════════
# Fonctions de physique (reprises de l'original, simplifiées)
# ════════════════════════════════════════════════════════════

# ─────────────────────────────────────────────────────────────
# collision – vérifie si Mario touche un tonneau
# Paramètres : aucun  |  Retour : touche (bool)
# ─────────────────────────────────────────────────────────────
def collision():
    global touche
    for i in range(len(tonX)):
        if (mX + 20 >= tonX[i] and mX <= tonX[i] + 26
                and mY + 30 >= tonY[i] and mY <= tonY[i] + 20):
            touche = True
    return touche


# ─────────────────────────────────────────────────────────────
# verif_echelle – dit si Mario peut monter/descendre une échelle
# Paramètres : aucun  |  Retour : monter, descendre, bougerCotes
# ─────────────────────────────────────────────────────────────
def verif_echelle():
    monter = False;  descendre = False;  bougerCotes = True
    for i in range(len(echX1)):
        if echX1[i] <= mX <= echX2[i] and echY1[i] <= mY <= echY2[i]:
            descendre = True;  monter = True;  bougerCotes = False
            if mY == echY1[i]:
                monter = False
                if echHautOk[i]:
                    bougerCotes = True
            if mY == echY2[i]:
                descendre = False
                if echBasOk[i]:
                    bougerCotes = True
        if monter or descendre:
            break
    return monter, descendre, bougerCotes


# ─────────────────────────────────────────────────────────────
# pente – ajuste la position y selon l'inclinaison de la plateforme
# Paramètres : y, x, sens_dir, objet  |  Retour : y ajusté ou mvt
# ─────────────────────────────────────────────────────────────
def pente(y, x, sens_dir, objet):
    global cptPente, mvt

    if 657 <= y <= 720:
        debut = 6;  fin = len(pentesX) - 1;  mvt_loc = 3
    elif (553 <= y <= 638) or (353 <= y <= 438):
        debut = 0;  fin = len(pentesX) - 2;  mvt_loc = -3
    elif (456 <= y <= 541) or (256 <= y <= 341):
        debut = 1;  fin = len(pentesX) - 1;  mvt_loc = 3
    elif 149 <= y <= 245:
        debut = 8;  fin = len(pentesX) - 2;  mvt_loc = -3
    else:
        debut = 0;  fin = 0;  mvt_loc = 0

    for i in range(debut, fin):
        if x == pentesX[i]:
            if (sautGauche or sautDroite) and objet == "mario":
                cptPente += 1
            else:
                if sens_dir == "droite":
                    y -= mvt_loc
                elif sens_dir == "gauche":
                    y += mvt_loc

    if (sautGauche or sautDroite) and objet == "mario":
        mvt = mvt_loc
        return mvt_loc
    return y


# ─────────────────────────────────────────────────────────────
# limites – détecte les bords de plateforme (chute de tonneaux)
# Paramètres : x, y  |  Retour : gauche (bool), droite (bool)
# ─────────────────────────────────────────────────────────────
def limites(x, y):
    gauche = True;  droite = True
    if 96 <= x <= 105:
        for i in range(len(bornGaucheY)):
            if bornGaucheY[i] - 49 <= y <= bornGaucheY[i]:
                gauche = False
    elif 660 <= x <= 669:
        for i in range(len(bornDroiteY)):
            if bornDroiteY[i] - 49 <= y <= bornDroiteY[i]:
                droite = False
    return gauche, droite


# ════════════════════════════════════════════════════════════
# Initialisation / réinitialisation du jeu
# ════════════════════════════════════════════════════════════

# ════════════════════════════════════════════════════════════
# Fonctions d'affichage HUD (reprises de l'original)
# ════════════════════════════════════════════════════════════

# ─────────────────────────────────────────────────────────────
# afficher_score – dessine un score sur 6 chiffres
# Paramètres : val (int), x (int), y (int)  |  Retour : aucun
# ─────────────────────────────────────────────────────────────
def afficher_score(val, x, y):
    scoreStr = str(val)
    nbZeros  = 6 - len(scoreStr)
    for i in range(nbZeros):
        ecran.blit(chiffresBlancs[0], (x, y))
        x += 24
    for i in range(len(scoreStr)):
        for j in range(10):
            if int(scoreStr[i]) == j:
                ecran.blit(chiffresBlancs[j], (x, y))
                x += 24


# ─────────────────────────────────────────────────────────────
# afficher_vies – dessine les icônes de vies
# Paramètres : aucun  |  Retour : aucun
# ─────────────────────────────────────────────────────────────
def afficher_vies():
    for i in range(vies):
        ecran.blit(imgVie, (60 + i * 20, 100))


# ─────────────────────────────────────────────────────────────
# ecran_fin – affiche l'écran de fin avec le curseur de sélection
# Paramètres : imgFin (Surface)  |  Retour : aucun
# ─────────────────────────────────────────────────────────────
def ecran_fin(imgFin):
    ecran.blit(imgFin, (0, 30))
    if choix == "bas":
        ecran.blit(imgCurseur, (270, 640))
    else:
        ecran.blit(imgCurseur, (270, 575))


def reset_partie():
    """Remet toutes les variables à leur valeur de départ."""
    global score, meilleurScore, vies, etat, choix
    global mX, mY, imgMario, sens
    global forceSaut, cptSaut, ptSaut, cptMort
    global sautGauche, sautDroite, sautPlace, touche
    global tonX, tonY, tonSens, chute, cptChute
    global tonGauche, tonDroite, imgTon, cptLance, lanceTonneau
    global cptPente, mvt, monter, descendre, bougerCotes
    global peutGauche, peutDroite

    if score > meilleurScore:
        meilleurScore = score
    score = 0;  vies = 2;  etat = "jeu";  choix = "haut"
    mX = 150;  mY = 720;  imgMario = mDroite;  sens = "droite"
    forceSaut = -7;  cptSaut = 0;  ptSaut = 0;  cptMort = 0
    sautGauche = False;  sautDroite = False
    sautPlace  = False;  touche = False
    tonX = [];  tonY = [];  tonSens = []
    chute = [];  cptChute = []
    tonGauche = [];  tonDroite = [];  imgTon = []
    cptLance = 0;  lanceTonneau = False
    cptPente = 0;  mvt = 0
    monter = False;  descendre = False;  bougerCotes = True
    peutGauche = True;  peutDroite = True


def reset_mario():
    """Replace Mario au départ sans toucher au score ni aux vies."""
    global mX, mY, imgMario, sens
    global forceSaut, cptSaut, ptSaut, cptMort
    global sautGauche, sautDroite, sautPlace, touche
    global tonX, tonY, tonSens, chute, cptChute
    global tonGauche, tonDroite, imgTon, cptLance, lanceTonneau, cptPente

    mX = 150;  mY = 720;  imgMario = mDroite;  sens = "droite"
    forceSaut = -7;  cptSaut = 0;  ptSaut = 0;  cptMort = 0
    sautGauche = False;  sautDroite = False
    sautPlace  = False;  touche = False
    tonX = [];  tonY = [];  tonSens = []
    chute = [];  cptChute = []
    tonGauche = [];  tonDroite = [];  imgTon = []
    cptLance = 0;  lanceTonneau = False;  cptPente = 0


# ════════════════════════════════════════════════════════════
# Affichage
# ════════════════════════════════════════════════════════════

def dessiner_ecran():
    ecran.fill(NOIR)

    # ── Écran titre ──────────────────────────────────────────
    if etat == "titre":
        ecran.blit(imgTitre, (54, 18))

    # ── Game Over ────────────────────────────────────────────
    elif etat == "game_over":
        ecran_fin(imgGameOver)
        afficher_score(score,         388, 387)
        afficher_score(meilleurScore, 485, 445)

    # ── Victoire ─────────────────────────────────────────────
    elif etat == "victoire":
        ecran_fin(imgVictoire)
        afficher_score(score,         388, 387)
        afficher_score(meilleurScore, 485, 445)

    # ── Jeu en cours / mort ──────────────────────────────────
    else:
        ecran.blit(imgNiveau, (31, -14))
        ecran.blit(pileTon,   (60, 188))
        ecran.blit(dkFace,    (130, 176))
        ecran.blit(pauline,   (335, 133))
        for i in range(len(imgTon)):
            ecran.blit(imgTon[i], (tonX[i], tonY[i]))
        ecran.blit(imgMario, (mX, mY))
        afficher_vies()
        afficher_score(score,         88,  40)
        afficher_score(meilleurScore, 327, 40)

    pygame.display.update()


# ════════════════════════════════════════════════════════════
# Variables globales initiales
# ════════════════════════════════════════════════════════════
etat         = "titre"
score        = 0
meilleurScore = 0
vies         = 2
choix        = "haut"

mX = 150;  mY = 720
imgMario  = mDroite
sens      = "droite"
forceSaut = -7;  cptSaut = 0;  ptSaut = 0;  cptMort = 0
sautGauche = False;  sautDroite = False;  sautPlace = False
touche    = False

tonX = [];  tonY = [];  tonSens = []
chute = [];  cptChute = []
tonGauche = [];  tonDroite = [];  imgTon = []
cptLance = 0;  lanceTonneau = False

cptPente = 0;  mvt = 0
monter   = False;  descendre = False;  bougerCotes = True
peutGauche = True;  peutDroite = True
cpt_cligno = 0


# ════════════════════════════════════════════════════════════
# BOUCLE PRINCIPALE
# ════════════════════════════════════════════════════════════
while True:

    # ── Événements ──────────────────────────────────────────
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit();  sys.exit()
        if event.type == KEYDOWN:
            if event.key == K_ESCAPE:
                pygame.quit();  sys.exit()
            if event.key in (K_SPACE, K_RETURN) and etat == "titre":
                reset_partie()

    touches = pygame.key.get_pressed()
    cpt_cligno += 1

    # ── Navigation dans les menus de fin ────────────────────
    if etat in ("game_over", "victoire"):
        if touches[K_UP]:
            choix = "haut"
        elif touches[K_DOWN]:
            choix = "bas"
        if touches[K_RETURN]:
            if choix == "haut":
                reset_partie()
            elif choix == "bas":
                pygame.quit();  sys.exit()

    # ── Logique du jeu ──────────────────────────────────────
    if etat == "jeu":

        # Collision Mario / tonneau
        touche = collision()

        # Limites gauche / droite de plateforme
        peutGauche, peutDroite = limites(mX, mY)

        # ── Mario en vie ────────────────────────────────────
        if not touche:

            monter, descendre, bougerCotes = verif_echelle()

            # Victoire : Mario atteint le sommet
            if mY <= 154:
                score += 500
                if score > meilleurScore:
                    meilleurScore = score
                etat = "victoire"

            # Gestion du saut en cours
            if sautGauche or sautDroite or sautPlace:
                cptSaut += 1
                mY      += forceSaut

                if cptSaut == 7:
                    forceSaut = 7            # Mario redescend

                if cptSaut == 14:
                    # Saut terminé
                    if ptSaut == 1:
                        score += 100         # Bonus : tonneau sauté
                    if sens == "droite":
                        imgMario = mDroite
                        mY      -= mvt * cptPente
                    else:
                        imgMario = mGauche
                        mY      += mvt * cptPente
                    forceSaut  = -7;  cptSaut   = 0
                    ptSaut     = 0;   cptPente  = 0
                    sautGauche = False;  sautDroite = False;  sautPlace = False

                # Déplacement horizontal pendant le saut
                if mX != 60 and mX != 710 and (mX != 320 or mY >= 232):
                    mvt = pente(mY, mX, sens, "mario")
                    if sautGauche and peutGauche:
                        mX -= 5
                    elif sautDroite and peutDroite:
                        mX += 5

                # Bonus si Mario saute par-dessus un tonneau
                for i in range(len(tonX)):
                    if (mX >= tonX[i] and mX <= tonX[i] + 28
                            and tonY[i] - 65 <= mY <= tonY[i] - 23):
                        ptSaut = 1

            # ── Logique des tonneaux ─────────────────────────
            for i in range(len(imgTon)):

                # Tonneau sorti → disparaît
                if tonX[i] <= 31:
                    tonX[i] = -30;  tonY[i] = -30

                # Vérifie si le tonneau doit tomber par un bord
                if not chute[i]:
                    tonGauche[i], tonDroite[i] = limites(tonX[i], tonY[i] - 15)
                    if not tonGauche[i] or not tonDroite[i]:
                        chute[i] = True

                # Sens du tonneau selon sa hauteur (plateformes alternées)
                if ((243 <= tonY[i] <= 255) or (415 <= tonY[i] <= 452)
                        or (611 <= tonY[i] <= 648)):
                    tonSens[i] = "droite"
                elif ((317 <= tonY[i] <= 353) or (513 <= tonY[i] <= 550)
                        or (709 <= tonY[i] <= 731)):
                    tonSens[i] = "gauche"

                if not chute[i]:
                    # Roulement sur la plateforme
                    if tonSens[i] == "droite":
                        tonX[i] += 10
                    else:
                        tonX[i] -= 10

                    tonY[i]  = pente(tonY[i] - 11, tonX[i], tonSens[i], "tonneau")
                    tonY[i] += 11

                    # Animation de rotation (cycle des 4 frames)
                    if imgTon[i] == seqTon[3]:
                        imgTon[i] = seqTon[0]
                    else:
                        for j in range(len(seqTon) - 1):
                            if imgTon[i] == seqTon[j]:
                                imgTon[i] = seqTon[j + 1]
                else:
                    # Tonneau en train de tomber entre deux plateformes
                    cptChute[i] += 1
                    if not tonGauche[i]:
                        tonX[i] -= 5
                    elif not tonDroite[i]:
                        tonX[i] += 5
                    tonY[i] += 7

                    if cptChute[i] == 8:
                        # Atterrissage sur la plateforme suivante
                        tonY[i]      += 6
                        cptChute[i]   = 0
                        chute[i]      = False
                        tonGauche[i]  = True
                        tonDroite[i]  = True

            # ── DK lance un tonneau aléatoirement ────────────
            if not lanceTonneau:
                if random.randint(0, 50) == 0:
                    lanceTonneau = True

            if lanceTonneau:
                cptLance += 1
                if cptLance == 20:
                    tonX.append(250);      tonY.append(243)
                    tonSens.append("droite")
                    imgTon.append(seqTon[0])
                    chute.append(False);   cptChute.append(0)
                    tonGauche.append(True);tonDroite.append(True)
                if cptLance == 40:
                    cptLance = 0;  lanceTonneau = False

            # Score incrémental
            score += 1

            # ── Commandes clavier (seulement si pas en saut) ─
            if not (sautGauche or sautDroite or sautPlace):

                if touches[K_LEFT] and bougerCotes and peutGauche and mX != 60:
                    mY = pente(mY, mX, sens, "mario")
                    if sens == "gauche":
                        mX -= 5
                    imgMario = mGauche
                    if touches[K_SPACE]:
                        sautGauche = True
                    sens = "gauche"

                elif touches[K_RIGHT] and bougerCotes and peutDroite and mX != 710:
                    mY = pente(mY, mX, sens, "mario")
                    if sens == "droite":
                        mX += 5
                    imgMario = mDroite
                    if touches[K_SPACE]:
                        sautDroite = True
                    sens = "droite"

                elif touches[K_UP] and monter:
                    mY      -= 5
                    imgMario = mEchelle

                elif touches[K_DOWN] and descendre:
                    mY      += 5
                    imgMario = mEchelle

                # Saut sur place
                if (touches[K_SPACE] and not sautGauche
                        and not sautDroite and bougerCotes):
                    sautPlace = True
                    imgMario  = mDroite if sens == "droite" else mGauche

        # ── Mario touché : séquence de mort ─────────────────
        else:
            if etat == "jeu":
                etat = "mort"
                cptMort = 0
                mY += 10
                imgMario = mMort

    elif etat == "mort":
        cptMort += 1
        imgMario = mMort
        if cptMort == 60:
            vies -= 1
            if vies < 0:
                if score > meilleurScore:
                    meilleurScore = score
                etat = "game_over"
            else:
                reset_mario()
                etat = "jeu"

    # ── Affichage ────────────────────────────────────────────
    dessiner_ecran()
    horloge.tick(30)

# ============================================================
# Fin du programme
# ============================================================
