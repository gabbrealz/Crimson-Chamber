<h1 align="center"><b>Crimson Chamber</b></h1>

<p align="center">
    A simple roguelike game coded in Python.<br><br>
    <img src="readme-images/character.png" alt="When you start the game" width="600">
</p>

## About the Project
Crimson Chamber is a roguelike game involving a blue, gun-wielding character that players can control. Players can press `W`, `A`, `S`, and `D` to move around. The character's gun will always be pointing towards the user's cursor, they can press and hold `Left Mouse Button` to shoot, or toggle auto-shoot by pressing `Left Shift`.

Crimson Chamber is a wave-based game, which means the player must survive against increasingly difficult waves of enemies. There are two enemy types, a *red humanoid being with horns* who can do melee attacks and a *mage wearing a wizard's robe* who can do range attacks by firing magic orbs.

<p align="center"><img src="readme-images/enemies.png" alt="Screen with a lot of enemies" width="550"></p>

Killing enemies will grant the player experience points. Gathering enough experience points will increase their level. Once the wave ends, the player can choose between three random upgrades for as many times as they leveled up during the wave.

<p align="center"><img src="readme-images/upgrades.png" alt="Screen with a lot of enemies" width="550"></p>

## How It's Made
**Python libraries used:** `pygame`, `random`, `json`, `math`

The program heavily relies on the `pygame` module for most of its functionality, some examples include:
- Handling everything the user sees on the screen
- Handling collisions (e.g. a bullet hits the enemy, an enemy's magic orb hits the player)
- Playing sound effects
- Keeping track of time for how long the wave lasts

However, the `math` module also played an important role. The program uses basic trigonometry to compute things like at which direction an enemy should be moving, how much a projectile should be moving relative to the x-axis and y-axis, and even how the player's gun should be angled to point at the user's cursor.

## Lessons Learned
In relevance to how I have grown as a programmer, this project greatly enhanced my knowledge about **Object-Oriented programming**. I also believe that my **logical thinking** has greatly improved by writing this program, especially considering that it is my first project to reach **1,400 lines of code**.

From a game development perspective, I have learned a lot from this project. I learned about **sprites**, how frames are drawn to give the illusion of motion, and also how math concepts like **trigonometry** is applied to game development to solve for the velocity or angle of objects.

## Installation
1. Make sure you have Python 3.10 or later.
2. Clone the repository and install dependencies:
    ```bash
    git clone https://github.com/gabbrealz/Crimson-Chamber.git
    cd Crimson-Chamber
    pip install -r requirements.txt
3. Run with this command: `python main.py`