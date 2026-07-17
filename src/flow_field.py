import numpy as np
from scipy.interpolate import RegularGridInterpolator


class FlowField:
    def __init__(self, Nx=100, Ny=100,
                 x_bounds=(-5, 5),
                 y_bounds=(-5, 5),
                 dt=0.001):
        self.Nx = Nx
        self.Ny = Ny
        self.x_bounds = x_bounds
        self.y_bounds = y_bounds
        self.potential_flows = []
        self.time = 0.0
        self.dt = dt

        self.X, self.Y = self.initialize_domain()
        self.U = None
        self.V = None
        self.PHI = np.full_like(self.X, 0)

    def add(self, potential_flow):
        self.potential_flows.append(potential_flow)

    def initialize_domain(self):
        x_min = self.x_bounds[0]
        x_max = self.x_bounds[1]
        y_min = self.y_bounds[0]
        y_max = self.y_bounds[1]

        xx = np.linspace(x_min, x_max, num=self.Nx)
        yy = np.linspace(y_min, y_max, num=self.Ny)

        X, Y = np.meshgrid(xx, yy)
        return X, Y

    def interpolate_velocity(self, x_c, y_c):
        pass

    def build_interpolator(self):
        xx = self.X[0, :]  # 1D array of x-coordinates
        yy = self.Y[:, 0]  # 1D array of y-coordinates
        U_interpolator = RegularGridInterpolator((xx, yy), self.U.T)
        V_interpolator = RegularGridInterpolator((xx, yy), self.V.T)

        self.U_interpolator = U_interpolator
        self.V_interpolator = V_interpolator


    def compute(self):
        for potential_flow in self.potential_flows:
            self.PHI += potential_flow.potential(self.X, self.Y)

    def compute_velocity_excluding(self, exclude_element):
        """Compute PHI and velocity, skipping one element."""
        phi_without = np.zeros_like(self.X)
        for elem in self.potential_flows:
            if elem is not exclude_element:
                phi_without += elem.potential(self.X, self.Y)
                
        dx = self.X[0, 1] - self.X[0, 0]
        dy = self.Y[1, 0] - self.Y[0, 0]

        U, V = np.gradient(phi_without, dx, dy, edge_order=2)
        V, U = U, V  # np.gradient returns (d/dy, d/dx) — swap needed
        
        xx = self.X[0, :]
        yy = self.Y[:, 0]
        U_interpolator = RegularGridInterpolator((xx, yy), U.T, bounds_error=False, fill_value=0.0)
        V_interpolator = RegularGridInterpolator((xx, yy), V.T, bounds_error=False, fill_value=0.0)
        
        return U_interpolator, V_interpolator

    def compute_velocity(self):
        dx = self.X[0, 1] - self.X[0, 0]
        dy = self.Y[1, 0] - self.Y[0, 0]

        self.U, self.V = np.gradient(self.PHI, dx, dy, edge_order=2)
        self.V, self.U = self.U, self.V  # np.gradient returns (d/dy, d/dx) — swap needed
        self.build_interpolator()

    def step(self):
        self.PHI = np.zeros_like(self.X)  # Reset PHI before recomputing
        self.compute()
        self.compute_velocity()

    def advance_doublets(self):
        for doublet in self.potential_flows:
            U_interp, V_interp = self.compute_velocity_excluding(doublet)
            u = U_interp([doublet.x0, doublet.y0])[0]
            v = V_interp([doublet.x0, doublet.y0])[0]
            
            doublet.x0 += u * self.dt
            doublet.y0 += v * self.dt

    def remove_out_of_bounds(self):
        new_flows = []
        for doublet in self.potential_flows:
            if (self.x_bounds[0] <= doublet.x0 <= self.x_bounds[1] and
                self.y_bounds[0] <= doublet.y0 <= self.y_bounds[1]):
                new_flows.append(doublet)
        self.potential_flows = new_flows
