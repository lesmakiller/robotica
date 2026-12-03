import rclpy
from geometry_msgs.msg import PoseStamped
from nav2_simple_commander.robot_navigator import BasicNavigator, TaskResult
from scipy.spatial.transform import Rotation as R


# Coordenadas en el marco map (x, y, yaw en grados).
WAYPOINTS = {
    'A': (0.070, -0.051, 4.824),      # Punto de inicio / Zona de carga
    'B': (3.591, 1.899, -88.023),     # Estanteria B
    'C': (8.602, -3.353, -111.374),   # Zona de despacho C
}


WAYPOINTS_BODEGA_AMPLIADA = {
    'A': (0.0, 0.0, 0.0),
    'B': (8.58047866821289, 8.132360458374023, 0.0),
    'C': (5.814128875732422, 1.4636762142181396, 0.0),
    'D': (9.332948684692383, -0.9480776786804199, 0.0),
    'E': (1.0722533464431763, 3.8022878170013428, 0.0),
    'F': (11.471199035644531, 8.130045890808105, 0.0),
}

WAYPOINTS_POR_MAPA = {
    'bodega_propia': WAYPOINTS,
    'bodega_ampliada': WAYPOINTS_BODEGA_AMPLIADA,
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

    try:
        mapa = navigator.declare_parameter('mapa', 'bodega_propia').value
        if mapa not in WAYPOINTS_POR_MAPA:
            disponibles = ', '.join(WAYPOINTS_POR_MAPA)
            navigator.get_logger().error(f'Mapa desconocido {mapa!r}. Opciones: {disponibles}')
            return 1

        waypoints = WAYPOINTS_POR_MAPA[mapa]
        destinos = ', '.join(waypoints)
        navigator.setInitialPose(crear_pose(navigator, *waypoints['A']))

        print("Esperando a que Nav2 esté activo...")
        navigator.waitUntilNav2Active()
        print(f"Nav2 listo. Mapa de la misión: {mapa}.")

        while rclpy.ok():
            destino = input(f"\nIngrese el destino ({destinos}) o 'Q' para salir: ").strip().upper()
            if destino == 'Q':
                break
            if destino not in waypoints:
                print(f"Destino inválido. Opciones: {destinos}.")
                continue

            gx, gy, gyaw = waypoints[destino]
            goal_pose = crear_pose(navigator, gx, gy, gyaw)
            print(f"Calculando ruta al punto {destino} ({gx:.3f}, {gy:.3f})...")
            task = navigator.goToPose(goal_pose)
            if task is None:
                codigo, mensaje = navigator.getTaskError()
                print(f"[ERROR] Meta {destino} rechazada ({codigo}): {mensaje}")
                continue

            while not navigator.isTaskComplete(task):
                feedback = navigator.getFeedback(task)
                if feedback:
                    dist = feedback.distance_remaining
                    print(f"Distancia restante al Punto {destino}: {dist:.2f} m", end='\r')

            resultado = navigator.getResult()
            if resultado == TaskResult.SUCCEEDED:
                print(f"\n[OK] El robot llegó al punto {destino}.")
            elif resultado == TaskResult.CANCELED:
                print(f"\n[CANCELADO] La misión hacia {destino} fue cancelada.")
            elif resultado == TaskResult.FAILED:
                codigo, mensaje = navigator.getTaskError()
                print(f"\n[ERROR] No se pudo alcanzar {destino} ({codigo}): {mensaje}")
    finally:
        navigator.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
