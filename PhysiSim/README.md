# PhysiSim

PhysiSim is a small Python + OpenGL (GLFW + PyOpenGL) learning project that visualizes:
- Projectile motion under constant gravity (2D).
- Perfectly elastic collisions between circles in 2D, including bounces on window boundaries.

The goal is to keep physics code clean and separate from rendering code.

## Physics (quick explanation)

### Projectile motion
A projectile launched with initial speed `v0` at angle `θ` has (ideal) kinematics:
- x(t) = x0 + v0*cos(θ)*t
- y(t) = y0 + v0*sin(θ)*t - 0.5*g*t^2

In real-time simulation, we update each frame using a small `dt`:
- vy <- vy - g*dt
- p  <- p + v*dt

### Elastic circle collision (2D)
When two circles overlap (distance between centers <= r1 + r2), we resolve a collision using an impulse along the collision normal.
For a perfectly elastic collision (restitution e = 1), velocities update by conserving momentum and kinetic energy along the line of impact.

Walls are treated as perfectly elastic: the velocity component normal to the wall is flipped.

## Controls

Global:
- ESC: Quit
- TAB: Toggle mode (Projectile / Collision)
- P: Pause/resume
- R: Reset current mode

Projectile mode:
- LEFT/RIGHT: Decrease/increase initial speed
- UP/DOWN: Increase/decrease launch angle
- SPACE: Launch (resets time to 0 with current parameters)
- R: Reset projectile to start position

Collision mode:
- R: Randomize circle positions/velocities

## Setup

Create a virtual environment (recommended), then:

```bash
pip install -r requirements.txt
