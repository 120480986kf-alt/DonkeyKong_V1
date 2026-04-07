# ============================================================
# Trinôme  : Sami, Raphaël, Quentin
# Projet   : NSI – Jeu Donkey Kong (Prototype)
# Classe   : 103  |  Année : 2025-2026
# Description : Prototype fonctionnel – Mario se déplace,
#               sauve Peach (Pauline) ou meurt.
#               Si Mario sauve Peach ou meurt, le jeu se ferme.
#               Pas de score, pas de vies, pas de menu.
# ============================================================

import pygame, sys, os, random
from pygame.locals import *

pygame.init()

# ─────────────────────────────────────────────────────────────
# Fenêtre
# ─────────────────────────────────────────────────────────────
LARGEUR, HAUTEUR = 800, 800
ecran   = pygame.display.set_mode((LARGEUR, HAUTEUR))
pygame.display.set_caption("Donkey Kong – Prototype NSI")
horloge = pygame.time.Clock()

NOIR = (0, 0, 0)

# ─────────────────────────────────────────────────────────────
# Chargement des images
# os.path.abspath(__file__) donne le chemin absolu du script.
# On cherche les assets dans le dossier "DonkeyKong" situé
# dans le même répertoire que le script → portable sur GitHub.
# ─────────────────────────────────────────────────────────────
ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'DonkeyKong')

def charger(f):
    """Charge une image depuis le dossier ASSETS."""
    return pygame.image.load(os.path.join(ASSETS, f))

# Décor du niveau
imgNiveau = charger("level.png")
pileTon   = charger("barrel-stack.png")   # pile de tonneaux devant DK

# Sprites de Mario (un par état)
mGauche  = charger("mario-left.png")      # Mario marche à gauche
mDroite  = charger("mario-right.png")     # Mario marche à droite
mEchelle = charger("marioClimb1.png")     # Mario sur une échelle
mMort    = charger("dead.png")            # Mario touché

# DK et Pauline (Peach)
dkFace  = charger("dkForward.png")
pauline = charger("pauline-help.png")

# Tonneaux – 4 frames pour l'animation de rotation
seqTon = [charger("barrel1.png"), charger("barrel2.png"),
          charger("barrel3.png"), charger("barrel4.png")]

# ─────────────────────────────────────────────────────────────
# Constantes de physique
# pentesX : positions X où les plateformes changent de hauteur
# echX1/echX2/echY1/echY2 : zones de détection des échelles
# echHautOk/echBasOk : peut-on sortir en haut/bas de l'échelle ?
# bornGaucheY/bornDroiteY : bords gauche/droit où les tonneaux tombent
# ─────────────────────────────────────────────────────────────
pentesX = [100, 140, 190, 240, 280, 330, 380,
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
# Fonctions de physique
# ════════════════════════════════════════════════════════════

def collision():
    """
    Vérifie si le sprite de Mario chevauche un tonneau.
    Retourne True si Mario est touché, False sinon.
    On compare les rectangles : Mario (mX, mY, 20px large, 30px haut)
    avec chaque tonneau (tonX[i], tonY[i], 26px large, 20px haut).
    """
    for i in range(len(tonX)):
        if (mX + 20 >= tonX[i] and mX <= tonX[i] + 26
                and mY + 30 >= tonY[i] and mY <= tonY[i] + 20):
            return True
    return False


def verif_echelle():
    """
    Vérifie si Mario est sur une échelle et ce qu'il peut faire.
    Retourne : monter (bool), descendre (bool), bougerCotes (bool).
    On compare la position de Mario avec chaque zone d'échelle.
    """
    monter = False;  descendre = False;  bougerCotes = True
    for i in range(len(echX1)):
        if echX1[i] <= mX <= echX2[i] and echY1[i] <= mY <= echY2[i]:
            descendre = True;  monter = True;  bougerCotes = False
            if mY == echY1[i]:          # sommet de l'échelle
                monter = False
                if echHautOk[i]:
                    bougerCotes = True
            if mY == echY2[i]:          # bas de l'échelle
                descendre = False
                if echBasOk[i]:
                    bougerCotes = True
        if monter or descendre:
            break
    return monter, descendre, bougerCotes


def pente(y, x, sens_dir, objet):
    """
    Ajuste la coordonnée y de Mario ou d'un tonneau selon
    l'inclinaison de la plateforme sur laquelle il se trouve.
    Chaque plateforme est légèrement inclinée : quand on avance
    sur une pente descendante, y augmente ; sur une pente montante, y diminue.
    Retourne y modifié (ou la valeur de mvt pendant un saut).
    """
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


def limites(x, y):
    """
    Détecte si un objet (x, y) est au bord d'une plateforme.
    Retourne (gauche, droite) : False = ce bord est un vide → l'objet tombe.
    Utilisé pour les tonneaux (ils tombent d'une plateforme à l'autre)
    et pour bloquer Mario en bord de carte.
    """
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
# Variables globales du jeu
# ════════════════════════════════════════════════════════════
etat = "jeu"   # "jeu" ou "mort"

# Position et sprite de Mario
mX = 150;  mY = 720
imgMario  = mDroite
sens      = "droite"

# Physique du saut
# forceSaut : vitesse verticale (négatif = monte, positif = descend)
# cptSaut   : compteur de frames depuis le début du saut (14 frames total)
# ptSaut    : 1 si Mario saute par-dessus un tonneau (non utilisé ici)
# cptMort   : compteur de frames après la mort avant fermeture
forceSaut = -7;  cptSaut = 0;  ptSaut = 0;  cptMort = 0

# Direction du saut
sautGauche = False;  sautDroite = False;  sautPlace = False

# Si Mario est touché par un tonneau
touche = False

# Listes parallèles : un élément par tonneau présent sur le terrain
# tonX[i], tonY[i]   : position du tonneau i
# tonSens[i]         : "gauche" ou "droite"
# chute[i]           : True si le tonneau est en train de tomber
# cptChute[i]        : compteur de frames de chute
# tonGauche[i]/tonDroite[i] : bords atteints
# imgTon[i]          : frame d'animation actuelle du tonneau
tonX = [];  tonY = [];  tonSens = []
chute = [];  cptChute = []
tonGauche = [];  tonDroite = [];  imgTon = []

# Gestion du lancer de tonneau par DK
# lanceTonneau : DK est en train de lancer
# cptLance     : compteur de frames du lancer
cptLance = 0;  lanceTonneau = False

# Variables de correction de position liées aux pentes
cptPente = 0;  mvt = 0

# Résultat de verif_echelle() et limites() au tour courant
monter   = False;  descendre = False;  bougerCotes = True
peutGauche = True;  peutDroite = True


# ════════════════════════════════════════════════════════════
# Affichage
# ════════════════════════════════════════════════════════════
def dessiner_ecran():
    """
    Dessine tous les éléments visuels :
    fond noir → niveau → pile DK → DK → Pauline → tonneaux → Mario.
    ecran.blit(surface, (x, y)) colle une image sur l'écran.
    pygame.display.update() envoie le résultat à l'écran.
    """
    ecran.fill(NOIR)
    ecran.blit(imgNiveau, (31, -14))    # décor du niveau
    ecran.blit(pileTon,   (60, 188))    # pile de tonneaux (décor)
    ecran.blit(dkFace,    (130, 176))   # Donkey Kong
    ecran.blit(pauline,   (335, 133))   # Pauline (Peach)
    for i in range(len(imgTon)):
        ecran.blit(imgTon[i], (tonX[i], tonY[i]))  # chaque tonneau actif
    ecran.blit(imgMario, (mX, mY))      # Mario
    pygame.display.update()


# ════════════════════════════════════════════════════════════
# BOUCLE PRINCIPALE
# Tourne 30 fois par seconde (horloge.tick(30)).
# À chaque tour : événements → logique → affichage.
# ════════════════════════════════════════════════════════════
while True:

    # ── 1. Événements système ────────────────────────────────
    # pygame.event.get() récupère tous les événements (clic croix, touches…)
    for event in pygame.event.get():
        if event.type == QUIT:                         # croix de la fenêtre
            pygame.quit();  sys.exit()
        if event.type == KEYDOWN and event.key == K_ESCAPE:
            pygame.quit();  sys.exit()

    # pygame.key.get_pressed() retourne un tableau de booléens :
    # True à l'index d'une touche si elle est maintenue enfoncée.
    touches = pygame.key.get_pressed()

    # ── 2. Logique du jeu ────────────────────────────────────
    if etat == "jeu":

        # Détecte si Mario touche un tonneau ce tour-ci
        touche = collision()

        # Détecte les bords de plateforme pour Mario
        peutGauche, peutDroite = limites(mX, mY)

        # ── Mario vivant ─────────────────────────────────────
        if not touche:

            monter, descendre, bougerCotes = verif_echelle()

            # VICTOIRE : Mario atteint Pauline (y assez haut)
            if mY <= 154:
                pygame.quit();  sys.exit()   # ferme le jeu

            # ── Physique du saut ─────────────────────────────
            # Le saut dure 14 frames : 7 frames de montée (forceSaut = -7)
            # puis 7 frames de descente (forceSaut = +7).
            if sautGauche or sautDroite or sautPlace:
                cptSaut += 1
                mY      += forceSaut         # déplace Mario verticalement

                if cptSaut == 7:
                    forceSaut = 7            # inversion : Mario redescend

                if cptSaut == 14:
                    # Fin du saut : remet tout à zéro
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

            # ── Logique des tonneaux ─────────────────────────
            for i in range(len(imgTon)):

                # Tonneau sorti par la gauche → le téléporte hors écran
                if tonX[i] <= 31:
                    tonX[i] = -30;  tonY[i] = -30

                # Vérifie si le tonneau doit tomber (bord de plateforme)
                if not chute[i]:
                    tonGauche[i], tonDroite[i] = limites(tonX[i], tonY[i] - 15)
                    if not tonGauche[i] or not tonDroite[i]:
                        chute[i] = True

                # Détermine la direction du tonneau selon sa hauteur
                # (les plateformes alternent gauche/droite)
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

                    # Suit la pente de la plateforme
                    tonY[i]  = pente(tonY[i] - 11, tonX[i], tonSens[i], "tonneau")
                    tonY[i] += 11

                    # Animation : cycle sur les 4 frames du tonneau
                    if imgTon[i] == seqTon[3]:
                        imgTon[i] = seqTon[0]
                    else:
                        for j in range(len(seqTon) - 1):
                            if imgTon[i] == seqTon[j]:
                                imgTon[i] = seqTon[j + 1]
                else:
                    # Tonneau en chute entre deux plateformes
                    cptChute[i] += 1
                    if not tonGauche[i]:
                        tonX[i] -= 5
                    elif not tonDroite[i]:
                        tonX[i] += 5
                    tonY[i] += 7              # tombe vers le bas

                    if cptChute[i] == 8:      # atterrissage
                        tonY[i]      += 6
                        cptChute[i]   = 0
                        chute[i]      = False
                        tonGauche[i]  = True
                        tonDroite[i]  = True

            # ── DK lance un tonneau aléatoirement ────────────
            # random.randint(0, 50) == 0 : probabilité 1/51 par frame
            # soit environ un lancer toutes les ~1,7 secondes à 30 FPS
            if not lanceTonneau:
                if random.randint(0, 50) == 0:
                    lanceTonneau = True

            if lanceTonneau:
                cptLance += 1
                if cptLance == 20:
                    # Ajoute un nouveau tonneau (apparaît au sommet)
                    tonX.append(250);       tonY.append(243)
                    tonSens.append("droite")
                    imgTon.append(seqTon[0])
                    chute.append(False);    cptChute.append(0)
                    tonGauche.append(True); tonDroite.append(True)
                if cptLance == 40:
                    cptLance = 0;  lanceTonneau = False

            # ── Commandes clavier (seulement si pas en saut) ─
            if not (sautGauche or sautDroite or sautPlace):

                if touches[K_LEFT] and bougerCotes and peutGauche and mX != 60:
                    mY = pente(mY, mX, sens, "mario")
                    if sens == "gauche":
                        mX -= 5
                    imgMario = mGauche
                    if touches[K_SPACE]:    # saut à gauche
                        sautGauche = True
                    sens = "gauche"

                elif touches[K_RIGHT] and bougerCotes and peutDroite and mX != 710:
                    mY = pente(mY, mX, sens, "mario")
                    if sens == "droite":
                        mX += 5
                    imgMario = mDroite
                    if touches[K_SPACE]:    # saut à droite
                        sautDroite = True
                    sens = "droite"

                elif touches[K_UP] and monter:
                    mY      -= 5            # monte l'échelle
                    imgMario = mEchelle

                elif touches[K_DOWN] and descendre:
                    mY      += 5            # descend l'échelle
                    imgMario = mEchelle

                # Saut sur place (sans direction)
                if (touches[K_SPACE] and not sautGauche
                        and not sautDroite and bougerCotes):
                    sautPlace = True
                    imgMario  = mDroite if sens == "droite" else mGauche

        # ── Mario touché par un tonneau ──────────────────────
        else:
            etat    = "mort"
            cptMort = 0
            mY     += 10           # Mario tombe légèrement
            imgMario = mMort

    # ── Séquence de mort ─────────────────────────────────────
    elif etat == "mort":
        cptMort += 1
        imgMario = mMort
        if cptMort == 60:          # 2 secondes à 30 FPS → ferme le jeu
            pygame.quit();  sys.exit()

    # ── 3. Affichage ─────────────────────────────────────────
    dessiner_ecran()
    horloge.tick(30)   # limite à 30 images par seconde

# ============================================================
# Fin du programme
# ============================================================
