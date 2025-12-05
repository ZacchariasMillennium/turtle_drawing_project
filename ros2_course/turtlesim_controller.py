import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist, Point
from turtlesim.msg import Pose
from turtlesim.srv import SetPen
import math
from collections import deque

class TurtlesimController(Node):

    def __init__(self):
        super().__init__('turtlesim_controller')
        self.pose = None
        
        self.twist_pub = self.create_publisher(Twist, '/turtle1/cmd_vel', 10)
        self.pose_sub = self.create_subscription(Pose, '/turtle1/pose', self.cb_pose, 10)
        self.mouse_sub = self.create_subscription(Point, '/mouse_target', self.cb_mouse, 10)
        self.pen_client = self.create_client(SetPen, '/turtle1/set_pen')
        
        while not self.pen_client.wait_for_service(timeout_sec=1.0):
            self.get_logger().info('Várakozás a SetPen service-re...')

        self.goal_queue = deque()
        self.current_goal = None
        self.is_drawing = False
        
        self.set_pen(off=True)

        self.timer = self.create_timer(0.1, self.control_loop)

    def set_pen(self, off):
        req = SetPen.Request()
        req.off = int(off)
        req.r = 255; req.g = 255; req.b = 255
        req.width = 3
        self.pen_client.call_async(req)

    def cb_pose(self, msg):
        self.pose = msg

    def cb_mouse(self, msg):
        self.goal_queue.append((msg.x, msg.y))

    def control_loop(self):
        if self.pose is None:
            return

        if self.current_goal is None:
            if len(self.goal_queue) > 0:
                next_x, next_y = self.goal_queue[0]
                
                dx_check = next_x - self.pose.x
                dy_check = next_y - self.pose.y
                dist_check = math.sqrt(dx_check**2 + dy_check**2)
                
                if dist_check > 0.5:
                    if self.is_drawing:
                        self.set_pen(off=True)
                        self.is_drawing = False
                
                self.current_goal = self.goal_queue.popleft()
            else:
                if self.is_drawing:
                    self.set_pen(off=True)
                    self.is_drawing = False
                self.twist_pub.publish(Twist())
                return

        goal_x, goal_y = self.current_goal
        dx = goal_x - self.pose.x
        dy = goal_y - self.pose.y
        distance = math.sqrt(dx**2 + dy**2)

        if distance < 0.1:
            if not self.is_drawing:
                self.set_pen(off=False)
                self.is_drawing = True
            
            self.current_goal = None
            return

        goal_theta = math.atan2(dy, dx)
        angle_diff = goal_theta - self.pose.theta

        while angle_diff > math.pi: angle_diff -= 2 * math.pi
        while angle_diff < -math.pi: angle_diff += 2 * math.pi

        msg = Twist()
        if abs(angle_diff) > 0.2:
            msg.linear.x = 0.0
            msg.angular.z = 2.0 * angle_diff
        else:
            msg.linear.x = 2.0 * distance
            msg.angular.z = 2.0 * angle_diff
            
        if msg.linear.x > 2.0: msg.linear.x = 2.0
        self.twist_pub.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    tc = TurtlesimController()
    rclpy.spin(tc)
    tc.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()