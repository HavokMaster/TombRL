from tombenv import TombEnv
from stable_baselines3 import PPO
import time
from stable_baselines3.common.vec_env import VecTransposeImage, DummyVecEnv, VecFrameStack

env = DummyVecEnv([lambda: TombEnv()])
env = VecFrameStack(env, n_stack=4)
env = VecTransposeImage(env)
model = PPO("CnnPolicy", env, verbose=1, tensorboard_log="./evals/", device="cuda")

timesteps = 0
for iteration in range(10):
    print(f"Starting training iteration {iteration+1}/10")
    #ensure file name is in accordance with timesteps trained
    model.learn(total_timesteps=500, tb_log_name=f"PPO_TOMB_{timesteps}")
    model.save(f"./models/PPO_TOMB_{timesteps}")
    timesteps += 500