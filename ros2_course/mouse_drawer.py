import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Point
import tkinter as tk

class MouseDrawer(Node):
    def __init__(self):
        super().__init__('mouse_drawer')
        self.publisher_ = self.create_publisher(Point, '/mouse_target', 10)
        
        self.root = tk.Tk()
        self.root.title("Rajzolj ide a teknőchöz!")
        
        self.canvas_size = 500
        self.sim_size = 11.08
        
        self.canvas = tk.Canvas(self.root, width=self.canvas_size, height=self.canvas_size, bg="white")
        self.canvas.pack()

        self.canvas.bind("<B1-Motion>", self.draw_and_publish)
        
        self.get_logger().info("Rajzoló node elindult. Rajzolj az ablakba!")

    def draw_and_publish(self, event):
        r = 2
        x_pixel, y_pixel = event.x, event.y
        self.canvas.create_oval(x_pixel-r, y_pixel-r, x_pixel+r, y_pixel+r, fill="blue", outline="blue")

        sim_x = (x_pixel / self.canvas_size) * self.sim_size
        
        sim_y = ((self.canvas_size - y_pixel) / self.canvas_size) * self.sim_size

        msg = Point()
        msg.x = float(sim_x)
        msg.y = float(sim_y)
        msg.z = 0.0
        self.publisher_.publish(msg)

    def run_gui(self):
        while rclpy.ok():
            self.root.update_idletasks()
            self.root.update()
            rclpy.spin_once(self, timeout_sec=0.01)

def main(args=None):
    rclpy.init(args=args)
    drawer = MouseDrawer()
    try:
        drawer.run_gui()
    except KeyboardInterrupt:
        pass
    finally:
        drawer.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()