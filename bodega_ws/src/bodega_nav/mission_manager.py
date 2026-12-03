import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from scipy.spatial.transform import Rotation as R


# Reemplaza estas coordenadas (x, y, yaw_grados) con las obtenidas en el Paso 4
WAYPOINTS = {
    'A': (0.0, 0.0, 0.0),      # Punto de inicio / Zona de carga
    'B': (1.5, 0.5, 90.0),     # Estanteria B
    'C': (-1.0, 1.2, 180.0),   # Zona de despacho C
}


def crear_pose(navigator, x, y, yaw_deg):
    pose = PoseStamped()
    pose.header.frame_id = 'map'
    pose.header.stamp = navigator.get_clock().now().to_msg()
    pose.pose.position.x = float(x)
    pose.pose.position.y = float(y)
    pose.pose.position.z = 0.0

    # Conversion de angulo Euler (yaw) a cuaternion [x, y, z, w]
    q = R.from_euler('z', yaw_deg, degrees=True).as_quat()
    pose.pose.orientation.x = float(q[0])
    pose.pose.orientation.y = float(q[1])
    pose.pose.orientation.z = float(q[2])
    pose.pose.orientation.w = float(q[3])
    return pose


def main():
    rclpy.init()
    navigator = BasicNavigator()

    # 1. Establecer pose inicial en el Punto A
    ax, ay, ayaw = WAYPOINTS['A']
    initial_pose = crear_pose(navigator, ax, ay, ayaw)
    navigator.setInitialPose(initial_pose)

    print("Esperando a que Nav2 este activo...")
    navigator.waitUntilNav2Active()
    print("Nav2 listo. Robot localizado en Punto A.")

    try:
        while rclpy.ok():
            destino = input("\nIngrese el destino (A, B, C) o 'Q' para salir: ").strip().upper()
            if destino == 'Q':
                break
            if destino not in WAYPOINTS:
                print("Destino invalido. Opciones: A, B, C.")
                continue

            gx, gy, gyaw = WAYPOINTS[destino]
            goal_pose = crear_pose(navigator, gx, gy, gyaw)
            print(f"Calculando ruta optima hacia el Punto {destino} ({gx}, {gy})...")
            navigator.goToPose(goal_pose)

            while not navigator.isTaskComplete():
                feedback = navigator.getFeedback()
                if feedback:
                    dist = feedback.distance_remaining
                    print(f"Distancia restante al Punto {destino}: {dist:.2f} m", end='\r')

            resultado = navigator.getResult()
            if resultado == TaskResult.SUCCEEDED:
                print(f"\n[OK] El robot llego exitosamente al Punto {destino}.")
            elif resultado == TaskResult.CANCELED:
                print(f"\n[CANCELADO] La mision hacia {destino} fue cancelada.")
            elif resultado == TaskResult.FAILED:
                print(f"\n[ERROR] No se pudo alcanzar el Punto {destino}.")
    finally:
        rclpy.shutdown()


if __name__ == '__main__':
    main()
