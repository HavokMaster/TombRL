from tombenv import TombEnv
from stable_baselines3.common.env_checker import check_env

env = TombEnv()

check_env(env)
env.close()