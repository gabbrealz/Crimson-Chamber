"""
Author: Christian Gabriel P. Agot

In partial fulfillment of the requiments for:
Programming Concepts and Logic - Finals Project (1st semester of freshman year)

Project Description:
- A Python game, enemies will surround the player. The player must keep attacking the enemies to
  survive. The objective is to stay alive as long as possible.
- Roguelike game genre
"""

import sys                      # Method for system exits
from pathlib import Path
import pygame                   # Library for the entire game
from random import randint      # Method for random enemy spawn points
from json import loads          # Method for loading data
import math                     # Library for calculating bullet trajectory and weapon direction

#  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  --
#  INITIALIZE PYGAME  -----  INITIALIZE PYGAME  -----  INITIALIZE PYGAME  -----  INITIALI
#  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  --

# INITIALIZE THE GAME
pygame.init()

keyPress = pygame.key.get_pressed()
mousePress = pygame.mouse.get_pressed()

# SCREEN DISPLAY
pygame.display.set_caption("AREA 241")

screen_width = pygame.display.Info().current_w - 213
screen_height = pygame.display.Info().current_h - 123
wscreen_scaling = screen_width / 1920
screen_scaling = screen_height / 1080
screen = pygame.display.set_mode((screen_width, screen_height), pygame.RESIZABLE | pygame.DOUBLEBUF)
screen.set_alpha(None)

#  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  --
#  LOADING FILES  -----  LOADING FILES  -----  LOADING FILES  -----  LOADING FILES  -----
#  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  --

# JSON FILE PATHS AND FILE NAMES
rootPath = Path(__file__).resolve().parent
saveFileName = "saves.json"

# JSON CONTAINING SPRITE SHEETS, IMAGES (For animation and graphics) AND BASE ATTRIBUTES
try:
    with open(rootPath/"savefiles"/saveFileName, "r") as f:
        saveFileTxt = f.read() 
    saveFileJSON = loads(saveFileTxt)
except PermissionError:
    print(f"\nPERMISSION ERROR! JSON file: \"{saveFileName}\"\n needs administrator permission to access or is being locked by other programs.\n")
    sys.exit(1)


# CREATING SEPARATE DICTIONARIES FROM THE JSON FILE
graphicsFile = saveFileJSON["GRAPHICS"]
sfxFile = saveFileJSON["SOUND_EFFECTS"]
systemProperties = saveFileJSON["SYSTEM"]
attributes = saveFileJSON["ATTRIBUTES"]

#  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  --
#  GRAPHICS & SFX -----  GRAPHICS & SFX  -----  GRAPHICS & SFX  -----  GRAPHICS & SFX  --
#  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  --

# FUNCTION WHICH LOADS IMAGES (Already converted into the pixel format of the program)
def return_image(fileName):
    return pygame.image.load(rootPath/"graphics"/fileName).convert_alpha()

# FUNCTION WHICH RETURNS SOUND EFFECT (With parameter to set its volume)
def return_sfx(fileName, volume=1.0):
    sound = pygame.mixer.Sound(rootPath/"sound_effects"/fileName)
    sound.set_volume(volume)
    return sound

# FUNCTION WHICH RETURNS FONT
def return_font(fileName, fontSize):
    return pygame.font.Font(rootPath/"graphics"/fileName, int(fontSize))


# DICTIONARY OF MOST GRAPHICS USED IN THE GAME (RENDERED)
graphics = {

    # HERO CHARACTER AND HERO ATTACK IMAGES AND SPRITE SHEETS
    "heroSprite": return_image(graphicsFile["heroSprite"]),
    "heroWeaponImage": return_image(graphicsFile["heroWeaponImage"]),
    "heroBulletImage": return_image(graphicsFile["heroBulletImage"]),

    # ENEMY CHARACTER SPRITE SHEETS AND ATTACK IMAGES
    "baseEnemySprite": return_image(graphicsFile["baseEnemySprite"]),
    "rangeEnemySprite": return_image(graphicsFile["rangeEnemySprite"]),
    "enemyBulletImage": return_image(graphicsFile["enemyBulletImage"]),

    # FONTS
    "waveFont": return_font(graphicsFile["waveFont"], 65*screen_scaling),
    "gameOverFont": return_font(graphicsFile["waveFont"], 150*screen_scaling),
    "mainFont": return_font(graphicsFile["mainFont"], 25*screen_scaling),
    "lvlUpFont": return_font(graphicsFile["titleFont"], 30*screen_scaling),
    "damagePlayerFont": return_font(graphicsFile["mainFont"], 35*screen_scaling),
    "cuteFont": return_font(graphicsFile["cuteFont"], 22*screen_scaling),
    "fpsFont": return_font(graphicsFile["cuteFont"], 35*screen_scaling),

    # GAME UI
    "cursor": return_image(graphicsFile["cursor"]),
    "gameBG": return_image(graphicsFile["gameBackground"]),
    "gameBGShade": return_image(graphicsFile["gameBGShade"]),
    "pauseBG": return_image(graphicsFile["pauseBG"]),
    "gameOverBG": return_image(graphicsFile["menuBG"]),
    "healthBar": return_image(graphicsFile["healthbar"]),
    "expBar": return_image(graphicsFile["expBar"]),
    "healthFill": return_image(graphicsFile["healthfill"]),
    "expFill": return_image(graphicsFile["expfill"]),
    "lvlUpCard": return_image(graphicsFile["lvlUpCard"]),

    # OTHERS (MISC)
    "expProjectile": return_image(graphicsFile["expProjectile"]),
    "menuBackground": return_image(graphicsFile["menuBackground"]),
    "gameIcon": return_image(graphicsFile["gameIcon"]),

}

soundFX = {

    # SFX FOR THE PLAYER
    "playerShoot": return_sfx(sfxFile["playerShoot"], 0.3),
    "playerHurt": return_sfx(sfxFile["playerHurt"], 0.3),

    # SFX FOR ENEMIES
    "enemyShoot": return_sfx(sfxFile["enemyShoot"], 0.3),

    # SFX FOR UI
    "mouseClick": return_sfx(sfxFile["mouseClick"], 0.3),
    "button": return_sfx(sfxFile["button"], 0.2),
    "upgCard": return_sfx(sfxFile["upgCard"], 0.3)

}

# SETTING THE GAME ICON IN THE DISPLAY WINDOW
icon = pygame.Surface((32,32), pygame.SRCALPHA)
icon.blit(graphics["gameIcon"], (0,0))
pygame.display.set_icon(icon)

# SETTING THE GAME BACKGROUND TO SCREEN SIZE
def change_bgscaling():
    global screen_height, screen_width, resizedGameBG, resizedGameBGShade, wscreen_scaling, screen_scaling, gameOverBG

    screen_height, screen_width = screen.get_height(), screen.get_width()
    wscreen_scaling, screen_scaling = screen_width/1920, screen_height/1080
    resizedGameBG = pygame.transform.scale(graphics["gameBG"], (screen_width, screen_height))
    resizedGameBGShade = pygame.transform.scale(graphics["gameBGShade"], (screen_width, screen_height))
    gameOverBG = pygame.transform.scale(graphics["gameOverBG"], (screen_width, screen_height))

change_bgscaling()

#  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  --
#  VARIABLES / ATTRIBUTES  -----  VARIABLES / ATTRIBUTES  -----  VARIABLES / ATTRIBUTES 
#  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  --

# PLAYER AND ENEMY BASE STATS (Things like maxHP, baseDMG, atkRange, etc.)
baseStats = attributes.copy()

# WAVE NUMBER GLOBAL VARIABLE
waveNum = 1

# GLOBAL VARIABLE TO BE PASSED ACROSS CLASSES, TURNS TRUE IF PLAYER'S MAX HP OR XP REQUIREMENT CHANGES
playerhp_changed = False
playerxp_changed = False
lvlChange = 0

# SPRITE GROUPS
mainGroup = pygame.sprite.Group()           ## For All sprites
playerProjectiles = pygame.sprite.Group()   ## For player projectiles
hostileSprites = pygame.sprite.Group()      ## For enemies
hostileProjectiles = pygame.sprite.Group()  ## For enemy projectiles
GUIgroup = pygame.sprite.Group()            ## For GUI
eventGroup = pygame.sprite.Group()          ## For level up events

# TIME
clock = pygame.time.Clock()

# FRAMES
gameFPS = saveFileJSON["SYSTEM"]["FPS"]
animationRate = saveFileJSON["SYSTEM"]["ANIMATION RATE"]

# GLOBAL VARIABLE FOR FRAME INDEPENDENCE
dt = 1

# GLOBAL VARIABLE FOR MOUSE POSITION
mousePos = pygame.mouse.get_pos()

#  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  --
#  CLASS & METHODS  -----  CLASS & METHODS  -----  CLASS & METHODS  -----  CLASS & METHOD
#  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  --

# FUNCTION WHICH GETS THE SPECIFIC FRAME FROM THE SPRITE SHEET OR IMAGE
def get_frame(sheet, sizePerFrame, rowColmn=[0,0], scale=[1,1]):
    frame = pygame.Surface((sizePerFrame[0], sizePerFrame[1]), pygame.SRCALPHA)
    frame.blit(sheet, (0,0), [rowColmn[0]*sizePerFrame[0], rowColmn[1]*sizePerFrame[1], sizePerFrame[0], sizePerFrame[1]])
    frame = pygame.transform.scale(frame, ((frame.get_width()*scale[0]), frame.get_height()*scale[1]))
    return frame

# FUNCTION WHICH RETURNS A SURFACE WITH TEXT. CAN USE NEWLINES BY USING THE "|" CHARACTER
def get_text(font, str, color):
    surfWidth, surfHeight, currentHeight = 0, 0, 0
    strList = str.split("|")
    txtSurfList = []
    for txt in strList:
        fontSurf = font.render(txt, False, color)
        if fontSurf.get_width() > surfWidth:
            surfWidth = fontSurf.get_width()
        surfHeight += fontSurf.get_height()
        txtSurfList.append([fontSurf, fontSurf.get_width(), fontSurf.get_height()])
    mainSurf = pygame.Surface((surfWidth, surfHeight), pygame.SRCALPHA)
    midWidth = surfWidth/2
    for surf in txtSurfList:
        mainSurf.blit(surf[0], (midWidth-surf[1]/2, currentHeight))
        currentHeight += surf[2]
    return mainSurf
            

# PARENT CLASS FOR CHARACTERS (Player or Enemy)
class Character(pygame.sprite.Sprite):
    def __init__(self, spriteSheet, XYpos, sizePerFrame, speed, maxHP, baseDMG, sizeScale=1):
        pygame.sprite.Sprite.__init__(self)
        # CHARACTER STATS
        self.maxHP = maxHP
        self.currentHP = maxHP
        self.speed = speed
        self.baseDMG = baseDMG
        self.right = True
        self.xpos, self.ypos = XYpos
        # CHARACTER IMAGE, SIZE, AND HITBOX
        self.sizePerFrame = (self.width, self.height) = sizePerFrame
        self.imgScale = sizeScale
        self.sizeScale = [sizeScale*wscreen_scaling, sizeScale*screen_scaling]
        self.spriteSheet = spriteSheet
        self.image = get_frame(spriteSheet, sizePerFrame, [0,0], self.sizeScale)
        self.rect = self.image.get_rect()
        self.rect.center = XYpos
        self.mask = pygame.mask.from_surface(self.image)
        # CHARACTER ANIMATION
        self.currentFrame = 0
        self.numOfFrames = int(spriteSheet.get_width()/sizePerFrame[0])
        self.frameRate = (speed/3)*animationRate*dt


class Player(Character):
    def __init__(self, spriteSheet, XYpos, 
                 sizePerFrame, speed, maxHP, baseDMG, sizeScale, experience, shootCooldown, atkRange, projectiles, bulletSpread, 
                 level=1):
        Character.__init__(self, spriteSheet, XYpos, sizePerFrame, speed, maxHP, baseDMG, sizeScale)
        self.xoldPos, self.yoldPos = self.xpos, self.ypos
        self.atkRange = atkRange
        self.projectiles = projectiles
        self.bulletSpread = bulletSpread
        self.level = level
        self.experience = experience
        self.shootCooldown = shootCooldown
        self.weapon = Weapon(self, graphics["heroWeaponImage"], *graphicsFile["playerWeaponArgs"])
        mainGroup.add(self)
        mainGroup.add(self.weapon)
        self.oldHP = maxHP
        self.expRequirement = baseStats["PLAYER_STARTING_EXPREQ"]
        self.damage = 1

    autoShoot = False
    lastFire = pygame.time.get_ticks()

    # PLAYER METHODS TO ATTACK
    def shoot_attack(self):
        now = pygame.time.get_ticks()
        if (now - self.lastFire) >= (self.shootCooldown*1000):
            if self.projectiles % 2 == 0:
                startAngle = self.weapon.angle-self.bulletSpread/2, self.weapon.angle+self.bulletSpread/2
                for i in range(1, int(self.projectiles/2)+1):
                    mainGroup.add(PlayerBullet(graphics["heroBulletImage"], (41,41), self.weapon, startAngle[0]+i*self.bulletSpread, *baseStats["PLAYER_BULLET"]))
                    mainGroup.add(PlayerBullet(graphics["heroBulletImage"], (41,41), self.weapon, startAngle[1]-i*self.bulletSpread, *baseStats["PLAYER_BULLET"]))
            else:
                mainGroup.add(PlayerBullet(graphics["heroBulletImage"], (41,41), self.weapon, self.weapon.angle, *baseStats["PLAYER_BULLET"]))
                for i in range(1, int((self.projectiles-1)/2)+1):
                    mainGroup.add(PlayerBullet(graphics["heroBulletImage"], (41,41), self.weapon, self.weapon.angle+i*self.bulletSpread, *baseStats["PLAYER_BULLET"]))
                    mainGroup.add(PlayerBullet(graphics["heroBulletImage"], (41,41), self.weapon, self.weapon.angle-i*self.bulletSpread, *baseStats["PLAYER_BULLET"]))
            self.lastFire = now
            soundFX["playerShoot"].play()

    # TOGGLES AUTO SHOOT
    def toggle_autoshoot(self):
        if self.autoShoot:
            self.autoShoot = False
        else:
            self.autoShoot = True

    # PLAYER METHODS TO CHANGE STATUS
    def check_level(self, expGained):
        global playerxp_changed, lvlChange
        self.experience += expGained
        if self.experience <= self.expRequirement:
            mainGroup.add(DisplayText(graphics["mainFont"],graphicsFile["PLAYERGAINEXP_COLOR"],
                                        graphicsFile["PLAYERGAINEXP_ALPHA"],f"+{expGained:.1f} EXP", self))
        else:
            while self.experience > self.expRequirement:
                self.level += 1
                lvlChange += 1
                mainGroup.add(DisplayText(graphics["mainFont"], graphicsFile["PLAYERLVLUP_COLOR"], 
                                          graphicsFile["PLAYERLVLUP_ALPHA"], "+1 LVL", self))
                self.experience -= self.expRequirement
                self.expRequirement = self.expRequirement*baseStats["PLAYER_EXPREQ_CURVE"]
            playerxp_changed = True
            
    def change_maxHP(self, addedAmt):
        global playerhp_changed
        self.maxHP += addedAmt
        self.oldHP = self.maxHP
        self.currentHP += addedAmt
        playerhp_changed = True

    def change_baseDMG(self, addedAmt):
        self.baseDMG += addedAmt

    def change_prcntDMG(self, addedAmt):
        self.damage += addedAmt*0.01

    def change_speed(self, addedAmt):
        addedAmt *= 0.1
        self.speed += addedAmt
        self.frameRate = (self.speed/3)*animationRate

    def change_shootCooldown(self, addedAmt):
        addedAmt *= 0.006
        self.shootCooldown -= addedAmt

    def change_bulletKB(self, addedAmt):
        global baseStats
        addedAmt *= 0.1
        baseStats["PLAYER_BULLET"][1] += addedAmt

    def change_bulletSize(self, addedAmt):
        global baseStats
        addedAmt *= 0.01
        baseStats["PLAYER_BULLET"][3] += addedAmt

    def change_atkRange(self, addedAmt):
        addedAmt *= 6
        self.atkRange += addedAmt

    def change_bulletCount(self, addedAmt):
        self.projectiles += addedAmt
        self.damage *= 0.9
        
    def change_bulletSpread(self, addedAmt):
        addedAmt *= 0.2
        self.bulletSpread -= addedAmt

    # PLAYER METHODS TO MOVE
    def move_left(self):
        self.xpos -= self.speed*wscreen_scaling*dt
    def move_right(self):
        self.xpos += self.speed*wscreen_scaling*dt
    def move_up(self):
        self.ypos -= self.speed*screen_scaling*dt
    def move_down(self):
        self.ypos += self.speed*screen_scaling*dt

    # FUNCTION WHICH SAVES CHARACTER'S OLD COORDINATES AND PREVENTS PLAYER FROM MOVING OUTSIDE SCREEN
    def updatePos(self):
        self.xoldPos, self.yoldPos = self.xpos, self.ypos
        if self.xoldPos+self.width/2 > screen_width:
            self.xpos = screen_width-self.width/2
        elif self.xoldPos-self.width/2 < 0:
            self.xpos = self.width/2
        if self.yoldPos-self.height/2 < 0:
            self.ypos = self.height/2
        elif self.yoldPos+self.height/2 > screen_height:
            self.ypos = screen_height-self.height/2

    # UPDATES PLAYER'S POSITION AND IMAGE ONSCREEN
    def update(self):
        # IF PLAYER HAS DIED
        if self.currentHP <= 0:
            gameOverTxt = graphics["gameOverFont"].render("GAME OVER", False, (255,255,255))
            gameOverTxtCopy = gameOverTxt.copy()
            while True:
                # EVENT HANDLER FOR QUIT
                for event in pygame.event.get():
                    if event.type == pygame.KEYDOWN:
                        if event.key == pygame.K_LSHIFT:
                            Player1.toggle_autoshoot()
                    elif event.type == pygame.VIDEORESIZE:
                        gamescreen_rescale(event.w, event.h)
                        gameOverTxtCopy = pygame.transform.scale(gameOverTxt, (gameOverTxt.get_width()*wscreen_scaling, gameOverTxt.get_height()*screen_scaling))
                        changeCursor((int(50*wscreen_scaling), int(50*screen_scaling)))
                    elif event.type == pygame.QUIT:
                        pygame.quit()
                        sys.exit(0)
                
                screen.blit(gameOverBG, (0,0))
                screen.blit(gameOverTxtCopy, gameOverTxtCopy.get_rect(center=(screen_width/2, screen_height/2)))
                pygame.display.flip()

                clock.tick(gameFPS)
        else:
            if self.autoShoot:
                self.shoot_attack()
            # IF PLAYER HAS NOT MOVED
            if (abs(self.xpos - self.xoldPos) == 0) and (abs(self.ypos - self.yoldPos) == 0):
                self.currentFrame = 0
                if self.right:
                    self.image = get_frame(self.spriteSheet, self.sizePerFrame, [0,1], self.sizeScale)
                else:
                    self.image = get_frame(self.spriteSheet, self.sizePerFrame, [0,0], self.sizeScale)
            # IF PLAYER HAS MOVED
            else:
                self.currentFrame += self.frameRate
                if self.currentFrame >= self.numOfFrames:
                    self.currentFrame = 0
                if self.right:
                    self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 1], self.sizeScale)
                else:
                    self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 0], self.sizeScale)
            # UPDATE COORDINATES
            self.rect = self.image.get_rect(center=(self.xpos,self.ypos))


# CLASS FOR PLAYER'S WEAPON
class Weapon(pygame.sprite.Sprite):
    def __init__(self, weapOwner, image, sizeOfImage, xyOffset):
        pygame.sprite.Sprite.__init__(self)
        self.unscaledIMG = image
        self.weapOwner = weapOwner
        self.sizeOfImage = sizeOfImage
        self.xyOffset = xyOffset
        self.angle = self.calculate_angle()
        self.originalIMG = get_frame(image, sizeOfImage, (0,0), self.weapOwner.sizeScale)
        self.flippedIMG = pygame.transform.flip(self.originalIMG, False, True)
        self.image = self.originalIMG
        self.rect = self.image.get_rect()

    # CALCULATE ANGLE FROM WEAPON POSITION TO MOUSE POSITION
    def calculate_angle(self):
        return math.degrees(math.atan2(-(mousePos[1] - self.weapOwner.ypos), (mousePos[0] - self.weapOwner.xpos)))

    # GET THE X AND Y POSITION OF WEAPON
    def get_xypos(self):
        if self.weapOwner.right:
            x = self.weapOwner.xpos - self.xyOffset[0]*self.weapOwner.sizeScale[0]
            y = self.weapOwner.ypos - self.xyOffset[1]*self.weapOwner.sizeScale[0]
        else:
            x = self.weapOwner.xpos + self.xyOffset[0]*self.weapOwner.sizeScale[1]
            y = self.weapOwner.ypos - self.xyOffset[1]*self.weapOwner.sizeScale[1]
        return x, y
    
    def change_scale(self):
        self.originalIMG = get_frame(self.unscaledIMG, self.sizeOfImage, (0,0), self.weapOwner.sizeScale)
        self.flippedIMG = pygame.transform.flip(self.originalIMG, False, True)

    def update(self):
        self.angle = self.calculate_angle()
        if mousePos[0] > self.weapOwner.xpos:
            self.weapOwner.right = True
            self.image = pygame.transform.rotate(self.originalIMG, self.angle)
            self.rect = self.image.get_rect(center=self.get_xypos())
        else:
            self.weapOwner.right = False
            self.image = pygame.transform.rotate(self.flippedIMG, self.angle)
            self.rect = self.image.get_rect(center=self.get_xypos())


# PARENT PROJECTILE CLASS FOR PLAYER AND ENEMY ATTACKS
class Projectile(pygame.sprite.Sprite):
    def __init__(self, image, size, prjctlOwner, angle, speed, knockback=0, kbDuration=0, scale=1):
        pygame.sprite.Sprite.__init__(self)
        # PROJECTILE STATS
        self.xypos = 0,0
        self.prjctlOwner = prjctlOwner
        self.knockback = knockback
        self.kbDuration = kbDuration
        self.speed = speed
        # PROJECTILE IMAGE, SIZE, ANGLE
        self.size = size
        self.scale = scale*wscreen_scaling , scale*screen_scaling
        self.image = get_frame(image, size, scale=self.scale)
        self.rect = self.image.get_rect()
        # PROJECTILE VELOCITY AND POSITION
        self.angle = angle
        self.directionx = math.cos(angle*math.pi/180)
        self.directiony = math.sin(angle*math.pi/180)
        self.velocityX, self.velocityY = self.directionx*self.speed, self.directiony*self.speed
        self.image = pygame.transform.rotate(self.image, angle)
        self.rect.center = self.xypos
        # PROJECTILE PRECISE HITBOX
        self.mask = pygame.mask.from_surface(self.image)

    # UPDATE PROJECTILE POSITION
    def update(self):
        self.xypos[0] += self.velocityX*wscreen_scaling*dt
        self.xypos[1] -= self.velocityY*screen_scaling*dt
        self.rect.center = (self.xypos[0], self.xypos[1])
        if (self.xypos[0] > screen_width) or (self.xypos[0] < 0) or (self.xypos[1] < 0) or (self.xypos[1] > screen_height):
            self.kill()


# PROJECTILE CLASS FOR PLAYER ATTACKS
class PlayerBullet(Projectile):
    def __init__(self, image, size, prjctlOwner, angle, speed, knockback, kbDuration, scale):
        Projectile.__init__(self, image, size, prjctlOwner, angle, speed, knockback, kbDuration, scale)
        playerProjectiles.add(self)
        self.atkRange = self.prjctlOwner.weapOwner.atkRange
        self.damage = self.prjctlOwner.weapOwner.baseDMG * self.prjctlOwner.weapOwner.damage
        self.xypos = self.set_xypos_offset(self.prjctlOwner.get_xypos())
        self.xrange = self.xypos[0]+self.atkRange*self.directionx 
        self.yrange = self.xypos[1]+self.atkRange*self.directiony
        self.xpositive = True if self.velocityX > 0 else False
        self.ypositive = True if self.velocityY > 0 else False


    # GET THE OFFSET POSITION OF PROJECTILE FROM THE WEAPON'S PIVOT POINT
    # This method makes sure the projectile's starting position is close to the tip of the weapon
    def set_xypos_offset(self, posXY):
        x = posXY[0] + (self.directionx*(self.prjctlOwner.sizeOfImage[0]/2))
        y = posXY[1] - (self.directiony*(self.prjctlOwner.sizeOfImage[1]/2))
        return [x,y]

    # INFLICT DAMAGE ON COLLIDED ENEMIES
    def inflict_damage(self, sprite):
        remainingDmg = self.damage - sprite.currentHP
        dmgDealt = self.damage if remainingDmg <= 0 else sprite.currentHP
        sprite.currentHP -= self.damage
        sprite.knockback = self.knockback*self.directionx, self.knockback*self.directiony
        sprite.kbDuration = self.kbDuration
        mainGroup.add(DisplayText(graphics["mainFont"], graphicsFile["ENEMYDAMAGED_COLOR"], 
                                      graphicsFile["ENEMYDAMAGED_ALPHA"], f"{dmgDealt:.1f}", sprite))
        if sprite.currentHP <= 0: sprite.trigger_death(1)
        if remainingDmg <= 0: self.kill()
        else: self.damage = remainingDmg

    # METHOD TO DETERMINE IF BULLET IS STILL WITHIN ATTACK RANGE
    def bullet_inrange(self):
        checkX = self.xypos[0] < self.xrange if self.xpositive else self.xypos[0] > self.xrange
        if not checkX: return False
        checkY = self.xypos[1] < self.yrange if self.ypositive else self.xypos[1] > self.yrange
        return checkY

    # MAIN UPDATE METHOD
    def update(self):
        self.xypos[0] += self.velocityX*wscreen_scaling*dt
        self.xypos[1] -= self.velocityY*screen_scaling*dt
        self.rect.center = (self.xypos[0], self.xypos[1])
        if not self.bullet_inrange():
            self.kill()


# PARENT CLASS FOR ENEMIES (Can only attack by moving close to the player)
class BaseEnemy(Character):
    def __init__(self, spriteSheet, XYpos, 
                 sizePerFrame, speed, maxHP, baseDMG, atkCooldown, expWorth, target=None):
        Character.__init__(self, spriteSheet, XYpos, sizePerFrame, speed, maxHP, baseDMG)
        hostileSprites.add(self)
        self.target = target
        self.expWorth = expWorth
        self.atkCooldown = atkCooldown
        self.lastAtk = pygame.time.get_ticks()
        self.attacking = False
        self.inflictedDamage = False
        self.attackFrameRate = (speed/2)*animationRate
        self.knockback = []
        self.kbDuration = 0
        self.update = self.update_normal


    # ENEMY METHOD TO FIND DIRECTION TO PLAYER
    def calculate_velocityXY(self):
        self.angle = math.atan2((self.ypos - self.target.ypos), (self.xpos - self.target.xpos))
        xdirection, ydirection = math.cos(self.angle), math.sin(self.angle)
        xvelocity, yvelocity = xdirection*self.speed, ydirection*self.speed
        return xvelocity, yvelocity
    
    # IF CALLED, WILL MAKE ENEMY ATTACK PLAYER
    def trigger_attack(self):
        if not self.attacking:
            self.attacking = True
            self.currentFrame = 0
            self.update = self.update_attack

    # ENEMY ATTACK METHOD
    def attack(self):
        if not self.inflictedDamage:
            self.target.currentHP -= self.baseDMG
            self.inflictedDamage = True
            mainGroup.add(DisplayText(graphics["damagePlayerFont"], graphicsFile["PLAYERDAMAGED_COLOR"], 
                                      graphicsFile["PLAYERDAMAGED_ALPHA"], f"-{self.baseDMG:.1f} HP", self.target))
            soundFX["playerHurt"].play()

    # UPDATE METHOD COMPONENT: ATTACK
    def update_attack(self):
        self.currentFrame += self.frameRate*2
        if int(self.currentFrame) == int(self.numOfFrames/2):
            self.attack()
        elif self.currentFrame >= self.numOfFrames:
            self.currentFrame = 0
            self.attacking = False
            self.inflictedDamage = False
            self.update = self.update_normal
        # UPDATE IMAGE
        if self.right:
            self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 3], self.sizeScale)
        else:
            self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 2], self.sizeScale)

    # IF CALLED, ENEMY WILL DIE
    def trigger_death(self, code):
        self.image = pygame.mask.from_surface(self.image).to_surface()
        self.image.set_colorkey((0,0,0))
        self.currentFrame = 0
        hostileSprites.remove(self)
        if code == 1:
            self.update = self.update_death 
        else:
            self.update = self.game_triggered_death

    # UPDATE METHOD COMPONENT: DEATH
    def update_death(self):
        self.currentFrame += self.frameRate  
        if self.currentFrame >= self.numOfFrames:
            ExpProjectile(graphics["expProjectile"],self,20,0.8)
            self.kill()
        if self.right:
            self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 5], self.sizeScale)
        else:
            self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 4], self.sizeScale)
            
    # UPDATE METHOD COMPONENT: GAME TRIGGERS THE DEATH
    def game_triggered_death(self):
        self.currentFrame += self.frameRate  
        if self.currentFrame >= self.numOfFrames:
            self.kill()
        if self.right:
            self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 5], self.sizeScale)
        else:
            self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 4], self.sizeScale)

    # UPDATE METHOD COMPONENT: NORMAL (MAIN)
    def update_normal(self):
        self.currentFrame += self.frameRate
        if self.currentFrame >= self.numOfFrames:
            self.currentFrame = 0
        # MOVE TOWARDS ENEMY TARGET AND APPLY KNOCKBACK IF APPLICABLE
        self.velocityXY = self.calculate_velocityXY()
        if self.xpos > self.target.xpos:
            self.right = False
            self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 0], self.sizeScale)
        else:
            self.right = True
            self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 1], self.sizeScale)
        if self.kbDuration == 0:
            self.xpos -= self.velocityXY[0]*wscreen_scaling*dt
            self.ypos -= self.velocityXY[1]*screen_scaling*dt
        else:
            self.kbDuration -= 1
            self.xpos -= (self.velocityXY[0] - self.knockback[0])*wscreen_scaling*dt
            self.ypos -= (self.velocityXY[1] + self.knockback[1])*screen_scaling*dt
            self.image = pygame.mask.from_surface(self.image).to_surface()
            self.image.set_colorkey((0,0,0))
        # UPDATE COORDINATES
        self.rect.center = self.xpos, self.ypos


class RangedEnemy(BaseEnemy):
    def __init__(self, spriteSheet, XYpos, 
                 sizePerFrame, speed, maxHP, baseDMG, atkCooldown, expWorth, atkRange, sizeScale, 
                 target):
        BaseEnemy.__init__(self, spriteSheet, XYpos, sizePerFrame, speed, maxHP, baseDMG, atkCooldown, expWorth, target)
        self.frameRate = (speed/2)*animationRate*dt
        self.atkRange = atkRange
        self.imgScale = sizeScale
        self.sizeScale = [sizeScale*wscreen_scaling, sizeScale*screen_scaling]
        self.lastProximityAtk = 0
        self.lastAtk = 0
        self.update = self.update_normal


    # ENEMY ATTACK METHODS
    def trigger_attack(self):
        if pygame.time.get_ticks()-self.lastProximityAtk >= 500:
            self.lastProximityAtk = pygame.time.get_ticks()
            self.target.currentHP -= self.baseDMG
            mainGroup.add(DisplayText(graphics["damagePlayerFont"], graphicsFile["PLAYERDAMAGED_COLOR"], 
                                    graphicsFile["PLAYERDAMAGED_ALPHA"], f"-{self.baseDMG:.1f} HP", self.target))
            soundFX["playerHurt"].play()

    def attack(self):
        if self.right:
            x = self.xpos+graphicsFile["RANGE_ENEMY_BULLETOFFSET"][0]
        else:
            x = self.xpos-graphicsFile["RANGE_ENEMY_BULLETOFFSET"][0]
        y = self.ypos-graphicsFile["RANGE_ENEMY_BULLETOFFSET"][1]
        self.angle = math.degrees(math.atan2(-(self.target.ypos-y), (self.target.xpos-x)))
        bullet = EnemyProjectile(graphics["enemyBulletImage"],(41,41), self, self.angle, *baseStats["ENEMY_BULLET"])
        mainGroup.add(bullet)
        hostileProjectiles.add(bullet)
        soundFX["enemyShoot"].play()
        self.lastAtk = pygame.time.get_ticks()

    def update_attack(self):
        self.currentFrame += self.frameRate
        if self.currentFrame >= self.numOfFrames:
            self.attack()
            self.currentFrame = 0
            self.attacking = False
            self.update = self.update_normal
        # UPDATE IMAGE
        if self.right:
            self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 3], self.sizeScale)
        else:
            self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 2], self.sizeScale)
        if self.kbDuration != 0:
            self.velocityXY = self.calculate_velocityXY()
            self.kbDuration -= 1
            self.xpos -= (self.velocityXY[0] - self.knockback[0])*wscreen_scaling*dt
            self.ypos -= (self.velocityXY[1] + self.knockback[1])*screen_scaling*dt
            self.image = pygame.mask.from_surface(self.image).to_surface()
            self.image.set_colorkey((0,0,0))
            self.rect.center = self.xpos, self.ypos

    def update_normal(self):
        self.currentFrame += self.frameRate
        if self.currentFrame >= self.numOfFrames:
            self.currentFrame = 0

        outsideRange = abs(self.target.xpos-self.xpos)>self.atkRange*wscreen_scaling or abs(self.target.ypos-self.ypos)>self.atkRange*screen_scaling
        if outsideRange or ((self.xpos+self.width/2 > screen_width) or (self.xpos-self.width/2 < 0)) or \
            ((self.ypos+self.height/2 > screen_height) or (self.ypos-self.height/2 < 0)):
            # MOVE TOWARDS ENEMY TARGET AND APPLY KNOCKBACK IF APPLICABLE
            self.velocityXY = self.calculate_velocityXY()
            if self.xpos > self.target.xpos:
                self.right = False
                self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 0], self.sizeScale)
            else:
                self.right = True
                self.image = get_frame(self.spriteSheet, self.sizePerFrame, [int(self.currentFrame), 1], self.sizeScale)
            if self.kbDuration == 0:
                self.xpos -= self.velocityXY[0]*wscreen_scaling*dt
                self.ypos -= self.velocityXY[1]*screen_scaling*dt
            else:
                self.kbDuration -= 1
                self.xpos -= (self.velocityXY[0] - self.knockback[0])*wscreen_scaling*dt
                self.ypos -= (self.velocityXY[1] + self.knockback[1])*screen_scaling*dt
                self.image = pygame.mask.from_surface(self.image).to_surface()
                self.image.set_colorkey((0,0,0))
            # UPDATE COORDINATES
            self.rect.center = self.xpos, self.ypos
        else:
            if abs((pygame.time.get_ticks()-self.lastAtk)/1000) >= self.atkCooldown:
                self.update = self.update_attack
            else:
                if self.xpos > self.target.xpos:
                    self.right = False
                    self.image = get_frame(self.spriteSheet, self.sizePerFrame, [0,0], self.sizeScale)
                else:
                    self.right = True
                    self.image = get_frame(self.spriteSheet, self.sizePerFrame, [0,1], self.sizeScale)
                if self.kbDuration != 0:
                    self.velocityXY = self.calculate_velocityXY()
                    self.kbDuration -= 1
                    self.xpos -= (self.velocityXY[0] - self.knockback[0])*wscreen_scaling*dt
                    self.ypos -= (self.velocityXY[1] + self.knockback[1])*screen_scaling*dt
                    self.image = pygame.mask.from_surface(self.image).to_surface()
                    self.image.set_colorkey((0,0,0))
                    self.rect.center = self.xpos, self.ypos

# RANGED ENEMY PROJECTILE CLASS
class EnemyProjectile(Projectile):
    def __init__(self, image, size, prjctlOwner, angle, speed, scale):
        Projectile.__init__(self, image, size, prjctlOwner, angle, speed, scale)
        self.speed = speed
        self.right = prjctlOwner.right
        self.xypos = self.set_xypos_offset()


    def set_xypos_offset(self):
        if self.right:
            x = self.prjctlOwner.xpos+graphicsFile["RANGE_ENEMY_BULLETOFFSET"][0]
        else:
            x = self.prjctlOwner.xpos-graphicsFile["RANGE_ENEMY_BULLETOFFSET"][0]
        y = self.prjctlOwner.ypos-graphicsFile["RANGE_ENEMY_BULLETOFFSET"][1]
        return [x,y]

    def inflict_damage(self):
        self.prjctlOwner.target.currentHP -= self.prjctlOwner.baseDMG
        mainGroup.add(DisplayText(graphics["damagePlayerFont"], graphicsFile["PLAYERDAMAGED_COLOR"], 
                                    graphicsFile["PLAYERDAMAGED_ALPHA"], f"-{self.prjctlOwner.baseDMG:.1f} HP", self.prjctlOwner.target))
        soundFX["playerHurt"].play()
        self.kill()

# EXP PROJECTILE CLASS
class ExpProjectile(pygame.sprite.Sprite):
    def __init__(self, image, prjctlOwner, speed, scale=0.8):
        pygame.sprite.Sprite.__init__(self)
        mainGroup.add(self)
        self.prjctlOwner = prjctlOwner
        self.xypos = [self.prjctlOwner.xpos, self.prjctlOwner.ypos]
        self.speed = speed
        self.angle = 0
        self.velocityX, self.velocityY = self.calculate_velocity()
        self.size = image.get_width(), image.get_height()
        self.origIMG = pygame.transform.scale(image, (self.size[0]*scale*wscreen_scaling, self.size[1]*scale*screen_scaling))
        self.origIMG = pygame.transform.flip(self.origIMG, True, False)
        self.image = self.origIMG.copy()
        self.rect = self.image.get_rect()
        self.mask = pygame.mask.from_surface(self.image)

    # CALCULATES DIRECTION AND SPEED OF PROJECTILE
    def calculate_velocity(self):
        self.angle = math.atan2(-(self.xypos[1]-self.prjctlOwner.target.ypos), (self.xypos[0]-self.prjctlOwner.target.xpos))
        xdirection, ydirection = math.cos(self.angle), math.sin(self.angle)
        xvelocity, yvelocity = xdirection*self.speed, ydirection*self.speed
        return xvelocity, yvelocity

    def update(self):
        self.velocityX, self.velocityY = self.calculate_velocity()
        self.xypos[0] -= self.velocityX*wscreen_scaling*dt
        self.xypos[1] += self.velocityY*screen_scaling*dt
        self.image = pygame.transform.rotate(self.origIMG, math.degrees(self.angle))
        self.rect = self.image.get_rect(center=self.xypos)
        if pygame.sprite.collide_mask(self.prjctlOwner.target, self):
            self.prjctlOwner.target.check_level(self.prjctlOwner.expWorth)
            self.kill()


class DisplayText(pygame.sprite.Sprite):
    def __init__(self, font, color, transparency, txt, sprite):
        pygame.sprite.Sprite.__init__(self)
        self.txt = txt
        self.font = font
        self.color = color
        self.image = font.render(txt, False, color)
        self.rect = self.image.get_rect(center=(sprite.xpos, sprite.ypos))
        self.transparency = transparency

    frame = 0

    def update(self):
        self.frame += 1*dt
        if self.frame >= 40:
            self.kill()
        else:
            self.image.set_alpha(self.transparency*self.frame)
            self.rect.centery -= dt

# THE HP AND XP BARS OF THE PLAYER AT THE TOP LEFT OF SCREEN
class PlayerBars(pygame.sprite.Sprite):
    def __init__(self, player):
        pygame.sprite.Sprite.__init__(self)
        GUIgroup.add(self)
        self.player = player
        self.playerBarPos = (graphicsFile["PLAYER_BAR_OFFSET"]*screen_scaling,graphicsFile["PLAYER_BAR_OFFSET"]*screen_scaling)
        self.playerBarBorder = graphicsFile["STATUSBAR_FILLPOS"]

        self.healthBar = graphics["healthBar"]
        self.healthFill = graphics["healthFill"]
        self.healthBarSize = [self.healthBar.get_width(), self.healthBar.get_height()]
        self.healthBar_pxPerHP = self.healthFill.get_width()/player.maxHP

        self.expBar = graphics["expBar"]
        self.expFill = graphics["expFill"]
        self.expBarSize = [self.expBar.get_width(), self.expBar.get_height()]
        self.expBar_pxPerExp = self.expFill.get_width()/self.player.expRequirement
        self.expBarOffset = graphicsFile["EXP_BAR_OFFSET"]
        self.expBarPos = (self.playerBarBorder[0],(self.healthBarSize[1]+self.expBarOffset+self.playerBarBorder[1]))

        self.origImage = pygame.Surface((self.healthBarSize[0], self.healthBarSize[1]+self.expBarOffset+self.expBarSize[1]), pygame.SRCALPHA)
        self.origImage.blit(self.healthBar, (0,0))
        self.origImage.blit(self.expBar,(0,self.healthBarSize[1]+self.expBarOffset))
        self.image = self.origImage.copy()
        self.rect = self.image.get_rect(topleft=self.playerBarPos)

    # METHODS TO UPDATE EXP BAR AND HP BAR PIXEL PER POINTs
    def update_pxPerHP(self):
        global playerhp_changed
        self.healthBar_pxPerHP = self.healthFill.get_width()/self.player.maxHP
        playerhp_changed = False

    def update_pxPerExp(self):
        global playerxp_changed
        self.expBar_pxPerExp = self.expFill.get_width()/self.player.expRequirement
        playerxp_changed = False

    def update_imageScaling(self):
        self.rect = self.image.get_rect(topleft=self.playerBarPos)
    
    # UPDATE METHOD
    def update(self):
        self.image = self.origImage.copy()
        self.image.blit(self.healthFill, self.playerBarBorder, 
                        ((0,0),(self.healthBar_pxPerHP*self.player.currentHP, self.healthFill.get_height())))
        self.hpPercent = graphics["cuteFont"].render(f"{self.player.currentHP:.1f}/{self.player.maxHP:.1f}", False, graphicsFile["HEALTH_PERCENTCOLOR"])
        self.hpPercent = pygame.transform.scale(self.hpPercent, (self.hpPercent.get_width(), self.hpPercent.get_height()))
        self.image.blit(self.hpPercent, 
                        (self.healthBarSize[0]/2-self.hpPercent.get_width()/2, self.healthBarSize[1]/2-self.hpPercent.get_height()/2))
        self.image.blit(self.expFill, self.expBarPos, 
                        ((0,0),(self.expBar_pxPerExp*self.player.experience, graphics["expBar"].get_height()*screen_scaling)))
        self.lvlTxt = graphics["cuteFont"].render(f"LVL {self.player.level}", False, graphicsFile["HEALTH_PERCENTCOLOR"])
        self.image.blit(self.lvlTxt, (self.expBarPos[0]+self.expBarSize[0]/2-self.lvlTxt.get_width(), 
        self.expBarPos[1]+self.expBarSize[1]/2-self.lvlTxt.get_height()))
        self.image = pygame.transform.scale(self.image, (self.image.get_width()*wscreen_scaling, self.image.get_height()*screen_scaling))


# THE WAVE NUMBER AT THE MIDDLE OF SCREEN, CONTROLS WHEN TO SPAWN ENEMIES AND DO LEVEL UP EVENTS    
class WaveNumber(pygame.sprite.Sprite):
    def __init__(self, player):
        pygame.sprite.Sprite.__init__(self)
        GUIgroup.add(self)
        self.player = player
        self.allowEnemies = False
        self.timeLeft = int(baseStats["BASE_TIME_PERWAVE"]+(waveNum**baseStats["TIME_PERWAVE_INCREMENT"]))
        self.waveNumTxt = graphics["waveFont"].render(f"WAVE 555", False, graphicsFile["WAVENUM_COLOR"])
        self.timeLeftTxt = graphics["waveFont"].render("0", False, graphicsFile["WAVENUM_COLOR"])
        self.origIMG = pygame.Surface((self.waveNumTxt.get_width(), self.waveNumTxt.get_height()+self.timeLeftTxt.get_height()), pygame.SRCALPHA)
        self.imgSize = self.origIMG.get_width(), self.origIMG.get_height()
        self.rect = self.origIMG.get_rect(center=(screen_width/2, self.imgSize[1]/2+graphicsFile["WAVENUM_OFFSET"]))
        self.now = 0

    # METHOD WHICH TRIGGERS NEXT WAVE
    def trigger_next_wave(self):
        self.allowEnemies = False
        for sprite in hostileSprites:
            sprite.trigger_death(0)
        for sprite in hostileProjectiles:
            sprite.kill()
        self.update = self.update_wait_beforeUpgrade

    # UPDATE COMPONENT: BEFORE DOING LEVEL UP EVENT
    def update_wait_beforeUpgrade(self):
        self.now += clock.get_time()/1000
        if self.now < 3:
            self.image = graphics["waveFont"].render(f"WAVE COMPLETE", False, graphicsFile["WAVENUM_COLOR"])
            self.image = pygame.transform.scale(self.image, (self.image.get_width()*wscreen_scaling, self.image.get_height()*screen_scaling))
            self.rect = self.image.get_rect(center=(screen_width/2, self.image.get_height()/2+graphicsFile["WAVENUM_OFFSET"]))
        else:
            self.now = 0
            if lvlChange != 0:
                self.update = self.update_whileUpgrade
                levelup_event(self.player)
            self.player.currentHP += self.player.maxHP*0.1
            mainGroup.add(DisplayText(graphics["mainFont"], (255,0,0),4,"+10% HP", self.player))
            self.update = self.update_wait_beforeStart

    # UPDATE COMPONENT: BEFORE START OF NEXT WAVE
    def update_wait_beforeStart(self):
        global waveNum
        self.now += clock.get_time()/1000
        if self.now < 3:
            self.image = graphics["waveFont"].render(f"Wave {waveNum+1} Incoming", False, graphicsFile["WAVENUM_COLOR"])
            self.image = pygame.transform.scale(self.image, (self.image.get_width()*wscreen_scaling, self.image.get_height()*screen_scaling))
            self.rect = self.image.get_rect(center=(screen_width/2, self.image.get_height()/2+graphicsFile["WAVENUM_OFFSET"]))
        else:
            waveNum += 1
            self.now = 0
            self.timeLeft = int(baseStats["BASE_TIME_PERWAVE"]+(waveNum**baseStats["TIME_PERWAVE_INCREMENT"]))
            increment_baseEnemyStats()
            increment_rangeEnemyStats()
            self.allowEnemies = True
            self.rect = self.origIMG.get_rect(center=(screen_width/2, self.imgSize[1]/2+graphicsFile["WAVENUM_OFFSET"]))
            self.update = self.update_running

    # UPDATE COMPONENT: WHILE PLAYER IS TAKING UPGRADES
    def update_whileUpgrade(self):
        self.image = graphics["waveFont"].render(f"Take Upgrades", False, graphicsFile["WAVENUM_COLOR"])
        self.image = pygame.transform.scale(self.image, (self.image.get_width()*wscreen_scaling, self.image.get_height()*screen_scaling))
        self.rect = self.image.get_rect(center=(screen_width/2, self.image.get_height()/2+graphicsFile["WAVENUM_OFFSET"]))

    # UPDATE COMPONENT: WHILE THE WAVE IS ONGOING
    def update_running(self):
        self.now += clock.get_time()/1000
        if self.now >= 1:
            self.timeLeft -= 1
            self.now = 0
        if self.timeLeft <= 0:
            self.trigger_next_wave()
        self.image = self.origIMG.copy()
        self.waveNumTxt = graphics["waveFont"].render(f"WAVE {waveNum}", False, graphicsFile["WAVENUM_COLOR"])
        self.timeLeftTxt = graphics["waveFont"].render(str(self.timeLeft), False, graphicsFile["WAVENUM_COLOR"])
        self.image.blit(self.waveNumTxt, (self.imgSize[0]/2-self.waveNumTxt.get_width()/2, 0))
        self.image.blit(self.timeLeftTxt,(self.imgSize[0]/2-self.timeLeftTxt.get_width()/2, self.imgSize[1]-self.timeLeftTxt.get_height()))
        self.image = pygame.transform.scale(self.image, (self.imgSize[0]*wscreen_scaling, self.imgSize[1]*screen_scaling))

    # UPDATE METHOD: GAME HAS JUST STARTED
    def update(self):
        self.now += clock.get_time()/1000
        if self.now < 3:
            self.image = graphics["waveFont"].render(f"Get Ready!", False, graphicsFile["WAVENUM_COLOR"])
            self.image = pygame.transform.scale(self.image, (self.image.get_width()*wscreen_scaling, self.image.get_height()*screen_scaling))
            self.rect = self.image.get_rect(center=(screen_width/2, self.image.get_height()/2+graphicsFile["WAVENUM_OFFSET"]))
        elif self.now < 5:
            self.image = self.origIMG.copy()
            self.waveNumTxt = graphics["waveFont"].render(f"WAVE {waveNum}", False, graphicsFile["WAVENUM_COLOR"])
            self.timeLeftTxt = graphics["waveFont"].render(str(self.timeLeft), False, graphicsFile["WAVENUM_COLOR"])
            self.image.blit(self.waveNumTxt, (self.imgSize[0]/2-self.waveNumTxt.get_width()/2, 0))
            self.image.blit(self.timeLeftTxt,(self.imgSize[0]/2-self.timeLeftTxt.get_width()/2, self.imgSize[1]-self.timeLeftTxt.get_height()))
            self.image = pygame.transform.scale(self.image, (self.imgSize[0]*wscreen_scaling, self.imgSize[1]*screen_scaling))
            self.rect = self.origIMG.get_rect(center=(screen_width/2, self.imgSize[1]/2+graphicsFile["WAVENUM_OFFSET"]))
        else:
            self.now = 0
            self.allowEnemies = True
            self.update = self.update_running

# CLASS FOR THE UPGRADE CARDS
class LevelUp_Card(pygame.sprite.Sprite):
    def __init__(self, player, startYpos, endXYpos):
        pygame.sprite.Sprite.__init__(self)
        self.clicked = False
        self.hover = False
        self.taken = False
        self.player = player
        self.xypos = endXYpos
        self.starty = startYpos
        self.image = graphics["lvlUpCard"].copy()
        self.imgSize = self.image.get_width(), self.image.get_height()
        self.speed = 20
        # WHAT MAKES THE UPGRADES RANDOMIZED
        self.rng = randint(1,100)
        # 50% CHANCE TO GET THE FOLLOWING UPGRADES:
        if self.rng < 50:
            self.upgradeList = [["DAMAGE",self.player.change_baseDMG], 
                                ["ATTACK|SPEED", self.player.change_shootCooldown], 
                                ["MOVE|SPEED",self.player.change_speed],
                                ["DAMAGE|PERCENT", self.player.change_prcntDMG]]
        # 40% CHANCE TO GET THE FOLLOWING UPGRADES:
        elif self.rng < 90:
            self.upgradeList = [["MAX HP",self.player.change_maxHP], 
                                ["ATTACK|RANGE",self.player.change_atkRange], 
                                ["BULLET|KNOCKBACK", self.player.change_bulletKB]]
        # 10% CHANCE TO GET THE FOLLOWING UPGRADES:
        else:
            self.upgradeList = [["BULLET|SIZE", self.player.change_bulletSize], 
                                ["BULLET|COUNT|-10% DAMAGE", self.player.change_bulletCount], 
                                ["BULLET|PRECISION", self.player.change_bulletSpread]]
        self.upgrade = self.upgradeList[randint(0, len(self.upgradeList)-1)]
        self.amount = randint(1,3) if self.upgrade[0] != "BULLET|COUNT|-10% DAMAGE" else 1

        self.upgradeTxt = get_text(graphics["lvlUpFont"],f"+{self.amount} {self.upgrade[0]}", graphicsFile["LVLUPFONT_COLOR"])
        self.image.blit(self.upgradeTxt, (self.imgSize[0]/2-self.upgradeTxt.get_width()/2, self.imgSize[1]/4-self.upgradeTxt.get_height()/2))

        # MAKING THE "TAKE UPGRADE" BUTTONS USING PYGAME METHODS (No images used)
        self.buttonSize = graphicsFile["TAKEUPGRADE_BUTTONSIZE"][0]*wscreen_scaling, graphicsFile["TAKEUPGRADE_BUTTONSIZE"][1]*screen_scaling
        self.buttonPos = self.imgSize[0]/2-self.buttonSize[0]/2, self.imgSize[1]/1.5-self.buttonSize[1]/2
        self.buttonSurf = pygame.Surface(self.buttonSize)
        self.buttonSurf.fill(graphicsFile["TAKEUPGRADE_BORDERCOLOR"])
        self.hoverButtonSurf = self.buttonSurf.copy()
        self.clickButtonSurf = self.buttonSurf.copy()

        self.takeUpgradeTxt = graphics["lvlUpFont"].render("TAKE", False, graphicsFile["LVLUPFONT_COLOR"])
        self.takeUpgradeTxt = pygame.transform.scale(self.takeUpgradeTxt,(self.takeUpgradeTxt.get_width()*wscreen_scaling, 
                                                                          self.takeUpgradeTxt.get_height()*screen_scaling))
        self.buttonSurf.fill(graphicsFile["TAKEUPGRADE_FILLCOLOR"], (*graphicsFile["TAKEUPGRADE_BORDERSIZE"], 
                                                                     self.buttonSize[0]-graphicsFile["TAKEUPGRADE_BORDERSIZE"][0]*2, 
                                                                     self.buttonSize[1]-graphicsFile["TAKEUPGRADE_BORDERSIZE"][1]*2))
        self.buttonSurf.blit(self.takeUpgradeTxt, self.takeUpgradeTxt.get_rect(center=(self.buttonSize[0]/2,self.buttonSize[1]/2)))
        self.hoverButtonSurf.fill(graphicsFile["TAKEUPGRADE_HOVERCOLOR"], (*graphicsFile["TAKEUPGRADE_BORDERSIZE"], 
                                                                           self.buttonSize[0]-graphicsFile["TAKEUPGRADE_BORDERSIZE"][0]*2, 
                                                                           self.buttonSize[1]-graphicsFile["TAKEUPGRADE_BORDERSIZE"][1]*2))
        self.hoverButtonSurf.blit(self.takeUpgradeTxt, self.takeUpgradeTxt.get_rect(center=(self.buttonSize[0]/2,self.buttonSize[1]/2)))
        self.clickButtonSurf.fill(graphicsFile["TAKEUPGRADE_CLICKCOLOR"], (*graphicsFile["TAKEUPGRADE_BORDERSIZE"], 
                                                                           self.buttonSize[0]-graphicsFile["TAKEUPGRADE_BORDERSIZE"][0]*2, 
                                                                           self.buttonSize[1]-graphicsFile["TAKEUPGRADE_BORDERSIZE"][1]*2))
        self.clickButtonSurf.blit(self.takeUpgradeTxt, self.takeUpgradeTxt.get_rect(center=(self.buttonSize[0]/2,self.buttonSize[1]/2)))
        self.normalCard = self.image.copy()
        self.normalCard.blit(self.buttonSurf, self.buttonPos)
        self.hoverCard = self.image.copy()
        self.hoverCard.blit(self.hoverButtonSurf, self.buttonPos)
        self.clickCard = self.image.copy()
        self.clickCard.blit(self.clickButtonSurf, self.buttonPos)
        self.normalCard1 = pygame.transform.scale(self.normalCard, (self.imgSize[0]*wscreen_scaling, self.imgSize[1]*screen_scaling))
        self.hoverCard1 = pygame.transform.scale(self.hoverCard, (self.imgSize[0]*wscreen_scaling, self.imgSize[1]*screen_scaling))
        self.clickCard1 = pygame.transform.scale(self.clickCard, (self.imgSize[0]*wscreen_scaling, self.imgSize[1]*screen_scaling))
        self.image = self.normalCard1
        self.rect = self.image.get_rect(center=(self.xypos[0], startYpos))
        self.buttonRect = pygame.Rect((self.rect.topleft[0]+self.buttonPos[0]*wscreen_scaling, 
                                       self.rect.topleft[1]+self.buttonPos[1]*screen_scaling), self.buttonSize)


    def update_imageScaling(self):
        self.normalCard1 = pygame.transform.scale(self.normalCard, (self.imgSize[0]*wscreen_scaling, self.imgSize[1]*screen_scaling))
        self.hoverCard1 = pygame.transform.scale(self.hoverCard, (self.imgSize[0]*wscreen_scaling, self.imgSize[1]*screen_scaling))
        self.clickCard1 = pygame.transform.scale(self.clickCard, (self.imgSize[0]*wscreen_scaling, self.imgSize[1]*screen_scaling))
        self.buttonSize = graphicsFile["TAKEUPGRADE_BUTTONSIZE"][0]*wscreen_scaling, graphicsFile["TAKEUPGRADE_BUTTONSIZE"][1]*screen_scaling
        self.buttonRect = pygame.Rect((self.rect.topleft[0]+self.buttonPos[0]*wscreen_scaling, 
                                       self.rect.topleft[1]+self.buttonPos[1]*screen_scaling), self.buttonSize)

    def update_mouseCheck(self):
        if self.buttonRect.collidepoint(mousePos):
            if not mousePress[0] and not self.clicked:
                self.image = self.hoverCard1
                if not self.hover:
                    soundFX["button"].play()
                    self.hover = True
            elif mousePress[0] and not self.clicked:
                self.image = self.clickCard1
                self.clicked = True
                self.hover = False
            elif not mousePress[0] and self.clicked:
                soundFX["mouseClick"].play()
                self.taken = True
        else:
            self.image = self.normalCard1
            self.clicked = False
            self.hover = False

    def update(self):
        self.image = self.normalCard1
        if self.rect.centery <= self.xypos[1]:
            self.rect.centery += self.speed*dt*screen_scaling
            self.buttonRect.centery += self.speed*dt*screen_scaling
        else:
            self.rect = self.image.get_rect(center=self.xypos)
            self.buttonRect = pygame.Rect((self.rect.topleft[0]+self.buttonPos[0]*wscreen_scaling, 
                                           self.rect.topleft[1]+self.buttonPos[1]*screen_scaling), self.buttonSize)
            self.update = self.update_mouseCheck


# METHOD FOR THE PLAYER'S LEVEL UP EVENT
def levelup_event(player):
    global dt, mousePos, mousePress, lvlChange
    pauseBgOverlay = pygame.transform.scale(graphics["pauseBG"], (screen_width, screen_height))

    ypos1 = -graphics["lvlUpCard"].get_width()
    ypos2, ypos3 = ypos1*1.5, ypos1*2
    pos2 = screen_width/2, screen_height/2
    pos1 = pos2[0]-graphics["lvlUpCard"].get_width()-graphicsFile["TAKEUPGRADE_OFFSET"]*wscreen_scaling, pos2[1]
    pos3 = pos2[0]+graphics["lvlUpCard"].get_width()+graphicsFile["TAKEUPGRADE_OFFSET"]*wscreen_scaling, pos2[1]

    # STARTS THE EVENT
    player.autoShoot = False
    for _ in range(lvlChange):
        eventGroup.empty()
        card1, card2, card3 = LevelUp_Card(player, ypos1, pos1), LevelUp_Card(player, ypos2, pos2), LevelUp_Card(player, ypos3, pos3)
        eventGroup.add(card1)
        eventGroup.add(card2)
        eventGroup.add(card3)
        soundFX["upgCard"].play()

        while True:
            dt = 80/(clock.get_fps()+0.1)
            mousePos = pygame.mouse.get_pos()
            mousePress = pygame.mouse.get_pressed()
            player.updatePos()

            for event in pygame.event.get():
                if event.type == pygame.VIDEORESIZE:
                    gamescreen_rescale(event.w, event.h)
                    pos2 = screen_width/2, screen_height/2
                    pos1 = pos2[0]-graphics["lvlUpCard"].get_width()*wscreen_scaling-graphicsFile["TAKEUPGRADE_OFFSET"]*wscreen_scaling, pos2[1]
                    pos3 = pos2[0]+graphics["lvlUpCard"].get_width()*wscreen_scaling+graphicsFile["TAKEUPGRADE_OFFSET"]*wscreen_scaling, pos2[1]
                    pauseBgOverlay = pygame.transform.scale(pauseBgOverlay, (screen_width, screen_height))
                    card1.rect, card2.rect = card1.image.get_rect(center=pos1), card2.image.get_rect(center=pos2)
                    card3.rect = card3.image.get_rect(center=pos3)
                    for sprite in eventGroup:
                        sprite.update_imageScaling()
                    changeCursor((int(50*wscreen_scaling), int(50*screen_scaling)))
                elif event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit(0)
            
            if card1.taken:
                card1.upgrade[1](card1.amount)
                break
            elif card2.taken:
                card2.upgrade[1](card2.amount)
                break
            elif card3.taken:
                card3.upgrade[1](card3.amount)
                break

            screen.blit(resizedGameBG, (0,0))
            if playerxp_changed:
                HP_XP_BAR.update_pxPerExp()
            if playerhp_changed:
                HP_XP_BAR.update_pxPerHP()
            GUIgroup.update()
            mainGroup.draw(screen)
            GUIgroup.draw(screen)
            screen.blit(pauseBgOverlay, (0,0))
            eventGroup.update()
            eventGroup.draw(screen)
            display_fps()
            pygame.display.flip()
            clock.tick(gameFPS)
    lvlChange = 0


# METHODS TO INCREASE ENEMY STATS EVERY WAVE
def increment_baseEnemyStats():
    global baseStats
    baseStats["BASE_ENEMY"][2] += baseStats["BASE_ENEMYSTATS_INCREMENT"]+0.8
    baseStats["BASE_ENEMY"][3] += baseStats["BASE_ENEMYSTATS_INCREMENT"]
    baseStats["BASE_ENEMY"][5] *= baseStats["BASE_ENEMYSTATS_INCREMENT"]
    if waveNum > 3:
        baseStats["BASE_ENEMY_SPAWNRATE"] -= baseStats["BASE_ENEMY_SPAWNRATE_INCREMENT"]
    if waveNum == 8:
        baseStats["BASE_ENEMY_SPAWNRATE"] -= 0.3

def increment_rangeEnemyStats():
    global baseStats
    baseStats["RANGE_ENEMY"][2] += baseStats["RANGE_ENEMYSTATS_INCREMENT"]+0.03
    baseStats["RANGE_ENEMY"][3] += baseStats["RANGE_ENEMYSTATS_INCREMENT"]
    baseStats["RANGE_ENEMY"][5] *= baseStats["RANGE_ENEMYSTATS_INCREMENT"]
    baseStats["RANGE_ENEMY"][6] += baseStats["RANGE_ENEMYSTATS_INCREMENT"]
    if waveNum > 3:
        baseStats["RANGE_ENEMY_SPAWNRATE"] -= baseStats["RANGE_ENEMY_SPAWNRATE_INCREMENT"]

def display_fps():
    fpsTxt = graphics["fpsFont"].render("FPS: "+str(math.ceil(clock.get_fps())), False, (255,255,255))
    fpsTxt = pygame.transform.scale(fpsTxt, (fpsTxt.get_width()*wscreen_scaling, fpsTxt.get_height()*screen_scaling))
    pos = screen_width-fpsTxt.get_width()-10, 10
    screen.blit(fpsTxt, pos)

# GETS A RANDOM XY SPAWN POINT FOR ENEMY AT ANY POINT OUTSIDE SCREEN
def get_randomXYpos():
    whichSide = randint(1,4)
    if whichSide == 1:
        x = 0
        y = randint(0, screen_height)
    elif whichSide == 2:
        x = screen_width
        y = randint(0, screen_height)
    elif whichSide == 3:
        x = randint(0, screen_width)
        y = 0
    elif whichSide == 4:
        x = randint(0, screen_width)
        y = screen_height
    return [[x, y], whichSide]

# GETS A RANDOM AREA SPAWN POINT FOR ENEMY
def get_randomSpawnArea():
    rectSize = randint(250,450)
    pos = get_randomXYpos()
    if pos[1] == 1: rectPos = pos[0][0]-rectSize, pos[0][1]
    elif pos[1] == 2: rectPos = pos[0][0]+rectSize, pos[0][1]
    elif pos[1] == 3: rectPos = pos[0][0], pos[0][1]-rectSize
    elif pos[1] == 4: rectPos = pos[0][0], pos[0][1]+rectSize
    return pygame.Rect(rectPos, (rectSize, rectSize))

# GETS A RANDOM XY SPAWN POINT FOR ENEMY WITHIN A GIVEN AREA
def get_randomAreaPos(rect):
    x = randint(rect.left, rect.left+rect.width)
    y = randint(rect.top, rect.top+rect.height)
    return x, y


# FUNCTION WHICH SPAWNS ENEMY
# lastBaseEnemySpawn indicates the last time an enemy was spawned (Value used to have spawn cooldown)
lastBaseEnemySpawn = 0
lastRangeEnemySpawn = 0
def spawn_baseEnemies(target):
    global lastBaseEnemySpawn
    now = pygame.time.get_ticks()
    if (now - lastBaseEnemySpawn) >= (baseStats["BASE_ENEMY_SPAWNRATE"]*1000):
        if waveNum < 3:
            enemy = BaseEnemy(graphics["baseEnemySprite"], get_randomXYpos()[0], *baseStats["BASE_ENEMY"], target)
            mainGroup.add(enemy)
            lastBaseEnemySpawn = now
        elif waveNum < 10:
            spawnArea = get_randomSpawnArea()
            numOfEnemies = randint(1,3)
            for _ in range(numOfEnemies):
                enemy = BaseEnemy(graphics["baseEnemySprite"], get_randomAreaPos(spawnArea), *baseStats["BASE_ENEMY"], target)
                mainGroup.add(enemy)
            lastBaseEnemySpawn = now
        else:
            spawnArea = get_randomSpawnArea()
            numOfEnemies = randint(2,5)
            for _ in range(numOfEnemies):
                enemy = BaseEnemy(graphics["baseEnemySprite"], get_randomAreaPos(spawnArea), *baseStats["BASE_ENEMY"], target)
                mainGroup.add(enemy)
            lastBaseEnemySpawn = now

def spawn_rangeEnemies(target):
    global lastRangeEnemySpawn
    now = pygame.time.get_ticks()
    if now - lastRangeEnemySpawn >= baseStats["RANGE_ENEMY_SPAWNRATE"] * 1000:
        numOfEnemies = randint(1,3)
        for _ in range(numOfEnemies):
            enemy = RangedEnemy(graphics["rangeEnemySprite"], get_randomXYpos()[0], *baseStats["RANGE_ENEMY"], target)
            mainGroup.add(enemy)
        lastRangeEnemySpawn = now


#  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  --
#  MAIN PROGRAM  -----  MAIN PROGRAM  -----  MAIN PROGRAM  -----  MAIN PROGRAM  -----  MA
#  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  -----  --

# METHOD TO CHANGE CURSOR IMAGE
def changeCursor(size):
    cursor = pygame.transform.scale(graphics["cursor"], size)
    pygame.mouse.set_cursor(pygame.cursors.Cursor((int(size[0]/2), int(size[1]/2)), cursor))

# CLASS OBJECTS
Player1 = Player(graphics["heroSprite"], (screen_width/2, screen_height/2), *baseStats["PLAYER"])
HP_XP_BAR = PlayerBars(Player1)
Wave = WaveNumber(Player1)
# SET CURSOR IMAGE
changeCursor((int(50*screen_scaling), int(50*screen_scaling)))

def gamescreen_rescale(screenwidth, screenheight):
    global screen
    screen = pygame.display.set_mode((screenwidth, screenheight), pygame.RESIZABLE | pygame.DOUBLEBUF)
    change_bgscaling()
    Player1.sizeScale[0] = baseStats["PLAYER"][4]*wscreen_scaling
    Player1.sizeScale[1] = baseStats["PLAYER"][4]*screen_scaling
    Player1.weapon.change_scale()
    Wave.rect.center = (screen_width/2, Wave.imgSize[1]/2+graphicsFile["WAVENUM_OFFSET"])
    for sprite in hostileSprites:
        sprite.sizeScale[0] = sprite.imgScale*wscreen_scaling
        sprite.sizeScale[1] = sprite.imgScale*screen_scaling
    HP_XP_BAR.update_imageScaling()

# PLAY GAME FUNCTION
def main_game():
    global keyPress, mousePress, mousePos, screen, screen_height, screen_width, screen_scaling
    global resizedGameBG, resizedGameBGShade, wscreen_scaling, dt

    run = True
    while run:

        dt = 80/(clock.get_fps()+0.1)

        # UPDATE PLAYER OLD POSITION
        Player1.updatePos()
        keyPress = pygame.key.get_pressed()
        mousePress = pygame.mouse.get_pressed()
        mousePos = pygame.mouse.get_pos()

        # SPAWN ENEMIES
        if Wave.allowEnemies:
            spawn_baseEnemies(Player1)
            spawn_rangeEnemies(Player1)

        # EVENT HANDLER FOR QUIT
        for event in pygame.event.get():
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LSHIFT:
                    Player1.toggle_autoshoot()
            elif event.type == pygame.VIDEORESIZE:
                gamescreen_rescale(event.w, event.h)
                changeCursor((int(50*wscreen_scaling), int(50*screen_scaling)))
            elif event.type == pygame.QUIT:
                run = False


        # EVENT HANDLER FOR KEYBOARD AND MOUSE INPUT
        if keyPress[pygame.K_w]:
            Player1.move_up()
        if keyPress[pygame.K_a]:
            Player1.move_left()
        if keyPress[pygame.K_s]:
            Player1.move_down()
        if keyPress[pygame.K_d]:
            Player1.move_right()
        if keyPress[pygame.K_SPACE] or mousePress[0]:
            Player1.shoot_attack()

        # CHECK FOR SPRITE COLLISIONS
        hostilesHit = pygame.sprite.groupcollide(playerProjectiles, hostileSprites, False, False)
        if hostilesHit:
            for bullet in hostilesHit.keys():
                for enemy in hostilesHit[bullet]:
                    if pygame.sprite.collide_mask(bullet, enemy):
                        bullet.inflict_damage(enemy)
                        break
        playerHit = pygame.sprite.spritecollide(Player1, hostileSprites, False)
        if playerHit:
            for enemy in playerHit:
                if pygame.sprite.collide_mask(Player1, enemy):
                    enemy.trigger_attack()
        bulletHitPlayer = pygame.sprite.spritecollide(Player1, hostileProjectiles, False)
        if bulletHitPlayer:
            for bullet in bulletHitPlayer:
                if pygame.sprite.collide_mask(Player1, bullet):
                    bullet.inflict_damage()


        # SCREEN UPDATE: BACKGROUND
        screen.blit(resizedGameBG, (0,0))
        # SCREEN UPDATE: SPRITES
        mainGroup.update()
        if playerxp_changed:
            HP_XP_BAR.update_pxPerExp()
        if playerhp_changed:
            HP_XP_BAR.update_pxPerHP()
        GUIgroup.update()
        mainGroup.draw(screen)
        # SCREEN UPDATE: UI
        screen.blit(resizedGameBGShade, (0,0))
        display_fps()
        GUIgroup.draw(screen)
        # SCREEN UPDATE
        pygame.display.flip()
        clock.tick(gameFPS)


if __name__ == "__main__":
# CALL MAIN
    main_game()