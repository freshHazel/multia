"""Keep inference sampling independent of the study seed."""
from hashlib import sha256

def arguments(parser):
    parser.add_argument('--temperature',type=float,default=0.)
    parser.add_argument('--top-p',type=float,default=1.)
    parser.add_argument('--sampling-seed',type=int)

def settings(temperature,top_p,seed):
    if not 0<=temperature<=2 or not 0<top_p<=1:
        raise ValueError('Invalid temperature or top_p')
    return dict(temperature=temperature,top_p=top_p,sampling_seed=seed)

def wire_seed(seed,sampling_seed):
    if sampling_seed is None:
        return seed
    return int(sha256(f'{seed}:{sampling_seed}'.encode()).hexdigest()[:8],16)
