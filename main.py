import os
import matplotlib.pyplot as plt
import numpy as np

from src.doublet import Doublet
from src.flow_field import FlowField

def save_frame(field, step):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))
    
    # Extract positions
    x_positions = [f.x0 for f in field.potential_flows]
    y_positions = [f.y0 for f in field.potential_flows]

    # Quiver plot
    ax1.pcolormesh(field.X, field.Y, field.PHI, cmap='RdBu_r', shading='auto')
    
    # Subsample quiver for better visibility (quiver can be too dense on 150x150 grid)
    skip = (slice(None, None, 5), slice(None, None, 5))
    ax1.quiver(field.X[skip], field.Y[skip], field.U[skip], field.V[skip], color='black')
    
    if x_positions:
        ax1.scatter(x_positions, y_positions, c='yellow', marker='o', s=30, edgecolors='black')
    ax1.set_xlabel('x')
    ax1.set_ylabel('y')
    ax1.set_title(f'Step {step} | Active doublets: {len(field.potential_flows)}')
    ax1.set_aspect('equal')
    
    # Streamplot
    ax2.pcolormesh(field.X, field.Y, field.PHI, cmap='RdBu_r', shading='auto')
    ax2.streamplot(field.X, field.Y, field.U, field.V, color='black', density=1.5)
    
    if x_positions:
        ax2.scatter(x_positions, y_positions, c='yellow', marker='o', s=30, edgecolors='black')
    ax2.set_xlabel('x')
    ax2.set_ylabel('y')
    ax2.set_title(f'Step {step} | Active doublets: {len(field.potential_flows)}')
    ax2.set_aspect('equal')
    
    plt.tight_layout()
    plt.savefig(f"output/frame_{step:04d}.png", dpi=100)
    plt.close(fig)

def main():
    # 3a - Create output directory
    os.makedirs("output", exist_ok=True)
    
    # 2 - Random Doublet Initialization
    np.random.seed(42)
    
    # Suggested parameters
    Nx, Ny = 150, 150
    x_bounds = (-8, 8)
    y_bounds = (-8, 8)
    dt = 0.01
    N = 15
    
    field = FlowField(Nx=Nx, Ny=Ny, x_bounds=x_bounds, y_bounds=y_bounds, dt=dt)
    
    # Positions uniformly distributed within bounds
    x_0_s = np.random.uniform(low=x_bounds[0], high=x_bounds[1], size=N)
    y_0_s = np.random.uniform(low=y_bounds[0], high=y_bounds[1], size=N)
    
    # Strengths randomly assigned: positive or negative, range +/-[5, 15]
    magnitudes = np.random.uniform(low=5, high=15, size=N)
    signs = np.random.choice([-1, 1], size=N)
    strengths = magnitudes * signs
    
    for i in range(N):
        d = Doublet(strength=strengths[i], x0=x_0_s[i], y0=y_0_s[i])
        field.add(d)

    # 3b - Time-stepping loop with dual visualization
    for step in range(200):
        field.step()  # computes PHI and velocity
        
        # Save plots every 20 steps (we save before advection, typically step 0 is initial state)
        if step % 20 == 0:
            save_frame(field, step)
            
        # Advance each doublet (with self-exclusion)
        field.advance_doublets()
        
        # Remove doublets outside bounds
        field.remove_out_of_bounds()

if __name__ == "__main__":
    main()