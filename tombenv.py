import gymnasium as gym
import numpy as np
from gymnasium import spaces
import vision, actions
import time
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s | %(levelname)s | %(message)s')

N_CHANNELS = 3
WIDTH = 128
HEIGHT = 128
N_DISCRETE_ACTIONS = 10
EPISODE_TIME_LIMIT = 240  # seconds
#Bar positions and color ranges
LARA_BAR = (60, 60, 380, 10)     # (x, y, w, h)
TREX_BAR = (850, 60, 380, 10)

# Lara (cyan)
lara_ranges = [
    (np.array([80, 50, 50]), np.array([140, 255, 255]))
]

# T-Rex (yellow,red,orange)
trex_ranges = [
    (np.array([20, 100, 100]), np.array([35, 255, 255])),   # yellow
    (np.array([0, 120, 120]), np.array([10, 255, 255])),    # red low
    (np.array([170, 120, 120]), np.array([180, 255, 255])),  # red high
    (np.array([10, 120, 120]), np.array([20, 255, 255])), # orange
]

class TombEnv(gym.Env):
    """Custom Environment for Tomb Raider Anniversary that follows gym interface."""

    metadata = {"render_modes": ["human"], "render_fps": 30}
    def _get_obs(self, frame):
        #Perform necessary transforms
        transformed_frame = vision.resize_frame(frame, WIDTH, HEIGHT)
        # transformed_frame = vision.transpose_frame(transformed_frame)
        return transformed_frame
    
    def _get_info(self, frame):
        lara_bar = vision.crop_bar(frame, LARA_BAR)
        trex_bar = vision.crop_bar(frame, TREX_BAR)
        return {
            "lara_health":vision.get_bar_health(lara_bar, lara_ranges, "ltr"),
            "trex_health":vision.get_bar_health(trex_bar, trex_ranges, "rtl"),
            "is_lara_dead":vision.is_black_screen(frame),
        }

    def _reload_game(self):
        actions.reload_game()
        time.sleep(2) # Wait for the game to reload
    
    def __init__(self):
        super().__init__()
        # Define action and observation space
        # They must be gym.spaces objects
        # Example when using discrete actions:
        self.action_space = spaces.MultiDiscrete([5, 3, 2, 2])
        # Example for using image as input (channel-first; channel-last also works):
        self.observation_space = spaces.Box(low=0, high=255,
                                            shape=(HEIGHT, WIDTH, N_CHANNELS), dtype=np.uint8)
        logging.info("TombEnv initialized.")
    def step(self, action):
        #Perform action
        taken_actions = actions.take_action(action)
        logging.info(f"Action(s) taken: {taken_actions}")
        #Capture frame from game window
        monitor = vision.get_game_window()
        frame = vision.get_frame(monitor)   
        
        #Get observation, info, reward, terminated, truncated
        observation = self._get_obs(frame)
        info = self._get_info(frame)
        reward = 0.0
        terminated = False
        truncated = False

        #time penalty
        reward += -1  # Small time penalty to encourage faster completion

        if "shoot" in taken_actions:
            reward += 10  # Reward for shooting, encourages the agent to shoot rather than just move
        
        if time.time() - self.start_time > EPISODE_TIME_LIMIT:  # End episode after 240 seconds
            logging.info("Episode time limit reached. Ending episode.")
            reward += -50  # Time penalty
            terminated = True
            truncated = True
        
        if info["lara_health"] != 0: # Only calculate damage if Lara's healthbar is visible
            if self.prev_state["lara_health"] == 0:
                self.prev_state["lara_health"] = 100 #If healthbar just appeared, set previous health to 100 to avoid huge negative reward
            lara_damage = abs(self.prev_state["lara_health"] - info["lara_health"])
            reward += -lara_damage  # Penalty for taking damage
            self.prev_state["lara_health"] = info["lara_health"]
            logging.info(f"Lara Health: {info['lara_health']:.2f}%, Damage Taken: {lara_damage:.2f}")
        
        if info["trex_health"] != 0: #Only calculate damage if T-Rex's healthbar is visible
            trex_damage = self.prev_state["trex_health"] - info["trex_health"]
            reward += trex_damage * 10  # Reward for damaging T-Rex
            if trex_damage > 10:
                reward += trex_damage * 50  # Bonus for significant damage to T-Rex
            self.prev_state["trex_health"] = info["trex_health"]
            logging.info(f"T-Rex Health: {info['trex_health']:.2f}%, Damage Dealt: {trex_damage:.2f}")
        
        if info["is_lara_dead"]:
            logging.info("Lara is dead. Ending episode.")
            reward += -100 #Penalty for death
            terminated = True

        logging.info(f"Reward: {reward:.2f}, Terminated: {terminated}, Truncated: {truncated}")
        return observation, reward, terminated, truncated, info

    def reset(self, seed=None, options=None):
        super().reset(seed=seed)
        self.start_time = time.time()
        logging.info("Episode reset. Starting new episode.")
        #Reload game to start of boss fight
        self._reload_game()

        #Capture frame from game window
        monitor = vision.get_game_window()
        frame = vision.get_frame(monitor)
        
        #Get initial observation and info
        observation = self._get_obs(frame)
        info = self._get_info(frame)
        
        #Set prev_state to refer in next step for reward calculation
        self.prev_state = info

        return observation, info
    
    def close(self):
        #Release all keys to prevent stuck keys
        logging.info("Closing environment.")
        actions.stop()