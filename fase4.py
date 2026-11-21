import logging
from abc import ABC, abstractmethod
from datetime import datetime


# 1. CONFIGURACIÓN DEL SISTEMA DE LOGS

logging.basicConfig(
    filename='software_fj.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s',
    encoding='utf-8'
)
# 2. EXCEPCIONES PERSONALIZADAS Y ENCADENAMIENTO
class SoftwareFJError(Exception):
    """Excepción base personalizada para todos los errores del sistema Software FJ."""
    pass

class ErrorCliente(SoftwareFJError):
    """Excepción lanzada ante fallos en los datos o validaciones de clientes."""
    pass

class ErrorServicio(SoftwareFJError):
    """Excepción lanzada ante parámetros inválidos o fallos en los servicios."""
    pass

class ErrorReserva(SoftwareFJError):
    """Excepción lanzada ante conflictos en la creación, confirmación o cancelación de reservas."""
    pass

# 3. CLASE ABSTRACTA BASE (Abstracción)

class EntidadBase(ABC):
    """
    Clase abstracta que representa una entidad general del sistema Software FJ.
    Establece un contrato para la representación en texto y validación de datos.
    """
    
    def __init__(self, id_entidad: str):
        self._id_entidad = id_entidad  # Encapsulación de ID

    @property
    def id_entidad(self) -> str:
        """Getter encapsulado para el ID de la entidad."""
        return self._id_entidad

    @abstractmethod
    def validar(self) -> bool:
        """Método abstracto que obliga a las clases hijas a implementar sus propias reglas de validación."""
        pass

    @abstractmethod
    def obtener_informacion(self) -> dict:
        """Método abstracto para retornar un diccionario con los datos de la entidad."""
        pass

# 4. CLASE CLIENTE (Encapsulación y Validaciones)

class Cliente(EntidadBase):
    """
    Representa a un cliente de Software FJ con validaciones rigurosas y encapsulación estricta.
    """
    
    def __init__(self, id_cliente: str, nombre: str, correo: str, telefono: str):
        super().__init__(id_cliente)
        # Asignación mediante setters para aplicar validaciones desde la instanciación
        self.nombre = nombre
        self.correo = correo
        self.telefono = telefono

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, value: str):
        if not value or not isinstance(value, str) or len(value.strip()) < 3:
            raise ErrorCliente(f"Nombre de cliente inválido: '{value}'. Debe tener al menos 3 caracteres.")
        self._nombre = value.strip()

    @property
    def correo(self) -> str:
        return self._correo

    @correo.setter
    def correo(self, value: str):
        if not value or "@" not in value or "." not in value:
            raise ErrorCliente(f"Correo electrónico inválido: '{value}'. Formato requerido: user@domain.com")
        self._correo = value.strip()

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, value: str):
        if not value or not value.isdigit() or len(value) < 7:
            raise ErrorCliente(f"Teléfono inválido: '{value}'. Debe contener solo dígitos y al menos 7 caracteres.")
        self._telefono = value.strip()

    def validar(self) -> bool:
        """Valida que los datos del cliente cumplan con los criterios internos."""
        try:
            if self._nombre and self._correo and self._telefono:
                return True
            return False
        except Exception as e:
            raise ErrorCliente("Error interno al validar el cliente.") from e

    def obtener_informacion(self) -> dict:
        return {
            "tipo": "Cliente",
            "id": self.id_entidad,
            "nombre": self.nombre,
            "correo": self.correo,
            "telefono": self.telefono
        }

# 5. CLASE ABSTRACTA SERVICIO Y POLIMORFISMO

class Servicio(ABC):
    """
    Clase abstracta que define la estructura común para los servicios ofrecidos por Software FJ.
    Implementa polimorfismo mediante métodos abstractos sobrescritos por las subclases.
    """
    
    def __init__(self, codigo: str, nombre_servicio: str, tarifa_base: float):
        self._codigo = codigo
        self._nombre_servicio = nombre_servicio
        self.tarifa_base = tarifa_base  # Usa propiedad setter

    @property
    def codigo(self) -> str:
        return self._codigo

    @property
    def nombre_servicio(self) -> str:
        return self._nombre_servicio

    @property
    def tarifa_base(self) -> float:
        return self._tarifa_base

    @tarifa_base.setter
    def tarifa_base(self, value: float):
        if value < 0:
            raise ErrorServicio(f"La tarifa base no puede ser negativa: {value}")
        self._tarifa_base = float(value)

    @abstractmethod
    def calcular_costo(self, *args, **kwargs) -> float:
        """Método polimórfico abstracto para calcular costos según las reglas de cada servicio."""
        pass

    @abstractmethod
    def describir_servicio(self) -> str:
        """Método abstracto para obtener la descripción detallada del servicio."""
        pass

    @abstractmethod
    def validar_parametros(self, *args, **kwargs) -> bool:
        """Valida los parámetros específicos de cada tipo de servicio."""
        pass

# 6. CLASES DERIVADAS DE SERVICIOS (Herencia)

class ReservaSala(Servicio):
    """Servicio especializado 1: Reserva de salas físicas o virtuales para reuniones."""
    
    def __init__(self, codigo: str, nombre: str, tarifa_base: float, capacidad: int):
        super().__init__(codigo, nombre, tarifa_base)
        self.capacidad = capacidad

    @property
    def capacidad(self) -> int:
        return self._capacidad

    @capacidad.setter
    def capacity(self, value: int): # Nota: propiedad interna controlada
        pass

    @property
    def capacidad(self) -> int:
        return self._capacidad

    @capacidad.setter
    def capacidad(self, value: int):
        if value <= 0:
            raise ErrorServicio("La capacidad de la sala debe ser mayor a 0.")
        self._capacidad = int(value)

    def validar_parametros(self, horas: int = 0, *args, **kwargs) -> bool:
        if horas <= 0:
            raise ErrorServicio(f"Cantidad de horas inválida ({horas}) para reserva de sala.")
        return True

    def calcular_costo(self, horas: int = 1, incluir_proyector: bool = False, descuento_porcentaje: float = 0.0) -> float:
        """
        Método sobrecargado mediante argumentos opcionales y predeterminados.
        Calcula el costo considerando horas, cargos adicionales por proyector y descuentos.
        """
        self.validar_parametros(horas=horas)
        costo = self.tarifa_base * horas
        if incluir_proyector:
            costo += 50.0  # Cargo fijo por proyector
        if descuento_porcentaje > 0:
            costo -= costo * (descuento_porcentaje / 100.0)
        return round(costo, 2)

    def describir_servicio(self) -> str:
        return f"Reserva de Sala: '{self.nombre_servicio}' (Capacidad: {self.capacidad} personas, Tarifa base: ${self.tarifa_base}/hr)"

class AlquilerEquipos(Servicio):
    """Servicio especializado 2: Alquiler temporal de equipos tecnológicos."""
    
    def __init__(self, codigo: str, nombre: str, tarifa_base: float, tipo_equipo: str):
        super().__init__(codigo, nombre, tarifa_base)
        self.tipo_equipo = tipo_equipo

    def validar_parametros(self, dias: int = 0, *args, **kwargs) -> bool:
        if dias <= 0:
            raise ErrorServicio(f"Cantidad de días inválida ({dias}) para alquiler de equipos.")
        return True

    def calcular_costo(self, dias: int = 1, seguro_inluido: bool = False) -> float:
        """Calcula el costo por días de alquiler, sumando seguro opcional si se requiere."""
        self.validar_parametros(dias=dias)
        costo = self.tarifa_base * dias
        if seguro_inluido:
            costo += 30.0 * dias  # Costo diario de seguro
        return round(costo, 2)

    def describir_servicio(self) -> str:
        return f"Alquiler de Equipo: '{self.nombre_servicio}' [Tipo: {self.tipo_equipo}, Tarifa base: ${self.tarifa_base}/día]"

class AsesoriaEspecializada(Servicio):
    """Servicio especializado 3: Asesorías técnicas o de arquitectura de software especializadas."""
    
    def __init__(self, codigo: str, nombre: str, tarifa_base: float, nivel_experto: str):
        super().__init__(codigo, nombre, tarifa_base)
        self.nivel_experto = nivel_experto

    def validar_parametros(self, sesiones: int = 0, *args, **kwargs) -> bool:
        if sesiones <= 0:
            raise ErrorServicio(f"Número de sesiones inválido ({sesiones}) para asesoría especializada.")
        return True

    def calcular_costo(self, sesiones: int = 1, impuestos: float = 19.0) -> float:
        """Calcula el costo de las asesorías aplicando impuestos configurables."""
        self.validar_parametros(sesiones= sesiones if 'sesions' in locals() else sesiones)
        costo_base = self.tarifa_base * sesiones
        costo_total = costo_base + (costo_base * (impuestos / 100.0))
        return round(costo_total, 2)

    def describir_servicio(self) -> str:
        return f"Asesoría Especializada: '{self.nombre_servicio}' (Nivel: {self.nivel_experto}, Tarifa base: ${self.tarifa_base}/sesión)"

. CLASES DERIVADAS DE SERVICIOS (Herencia)
# ==========================================

class ReservaSala(Servicio):
    """Servicio especializado 1: Reserva de salas físicas o virtuales para reuniones."""
    
    def __init__(self, codigo: str, nombre: str, tarifa_base: float, capacidad: int):
        super().__init__(codigo, nombre, tarifa_base)
        self.capacidad = capacidad

    @property
    def capacidad(self) -> int:
        return self._capacidad

    @capacidad.setter
    def capacity(self, value: int): # Nota: propiedad interna controlada
        pass

    @property
    def capacidad(self) -> int:
        return self._capacidad

    @capacidad.setter
    def capacidad(self, value: int):
        if value <= 0:
            raise ErrorServicio("La capacidad de la sala debe ser mayor a 0.")
        self._capacidad = int(value)

    def validar_parametros(self, horas: int = 0, *args, **kwargs) -> bool:
        if horas <= 0:
            raise ErrorServicio(f"Cantidad de horas inválida ({horas}) para reserva de sala.")
        return True

    def calcular_costo(self, horas: int = 1, incluir_proyector: bool = False, descuento_porcentaje: float = 0.0) -> float:
        """
        Método sobrecargado mediante argumentos opcionales y predeterminados.
        Calcula el costo considerando horas, cargos adicionales por proyector y descuentos.
        """
        self.validar_parametros(horas=horas)
        costo = self.tarifa_base * horas
        if incluir_proyector:
            costo += 50.0  # Cargo fijo por proyector
        if descuento_porcentaje > 0:
            costo -= costo * (descuento_porcentaje / 100.0)
        return round(costo, 2)

    def describir_servicio(self) -> str:
        return f"Reserva de Sala: '{self.nombre_servicio}' (Capacidad: {self.capacidad} personas, Tarifa base: ${self.tarifa_base}/hr)"

class AlquilerEquipos(Servicio):
    """Servicio especializado 2: Alquiler temporal de equipos tecnológicos."""
    
    def __init__(self, codigo: str, nombre: str, tarifa_base: float, tipo_equipo: str):
        super().__init__(codigo, nombre, tarifa_base)
        self.tipo_equipo = tipo_equipo

    def validar_parametros(self, dias: int = 0, *args, **kwargs) -> bool:
        if dias <= 0:
            raise ErrorServicio(f"Cantidad de días inválida ({dias}) para alquiler de equipos.")
        return True

    def calcular_costo(self, dias: int = 1, seguro_inluido: bool = False) -> float:
        """Calcula el costo por días de alquiler, sumando seguro opcional si se requiere."""
        self.validar_parametros(dias=dias)
        costo = self.tarifa_base * dias
        if seguro_inluido:
            costo += 30.0 * dias  # Costo diario de seguro
        return round(costo, 2)

    def describir_servicio(self) -> str:
        return f"Alquiler de Equipo: '{self.nombre_servicio}' [Tipo: {self.tipo_equipo}, Tarifa base: ${self.tarifa_base}/día]"

class AsesoriaEspecializada(Servicio):
    """Servicio especializado 3: Asesorías técnicas o de arquitectura de software especializadas."""
    
    def __init__(self, codigo: str, nombre: str, tarifa_base: float, nivel_experto: str):
        super().__init__(codigo, nombre, tarifa_base)
        self.nivel_experto = nivel_experto

    def validar_parametros(self, sesiones: int = 0, *args, **kwargs) -> bool:
        if sesiones <= 0:
            raise ErrorServicio(f"Número de sesiones inválido ({sesiones}) para asesoría especializada.")
        return True

    def calcular_costo(self, sesiones: int = 1, impuestos: float = 19.0) -> float:
        """Calcula el costo de las asesorías aplicando impuestos configurables."""
        self.validar_parametros(sesiones=sesions if 'sesions' in locals() else sesiones)
        costo_base = self.tarifa_base * sesiones
        costo_total = costo_base + (costo_base * (impuestos / 100.0))
        return round(costo_total, 2)

    def describir_servicio(self) -> str:
        return f"Asesoría Especializada: '{self.nombre_servicio}' (Nivel: {self.nivel_experto}, Tarifa base: ${self.tarifa_base}/sesión)"

# 7. CLASE RESERVA (Gestión Integral y Estados)

class Reserva:
    """
    Integra un Cliente, un Servicio, la duración/parámetros y el estado actual de la reserva.
    Maneja confirmaciones, cancelaciones y procesamiento con excepciones robustas.
    """
    
    contador_reservas = 1000

    def __init__(self, cliente: Cliente, servicio: Servicio, **kwargs_params):
        Reserva.contador_reservas += 1
        self._id_reserva = f"RES-{Reserva.contador_reservas}"
        self.cliente = cliente
        self.servicio = servicio
        self.kwargs_params = kwargs_params
        self.estado = "PENDIENTE"  # Estados: PENDIENTE, CONFIRMADA, CANCELADA
        self.costo_calculado = 0.0
        self.fecha_creacion = datetime.now()

    @property
    def id_reserva(self) -> str:
        return self._id_reserva

    def procesar_reserva(self):
        """
        Procesa la reserva calculando su costo mediante polimorfismo 
        y utilizando bloques try/except/else/finally.
        """
        logging.info(f"Iniciando procesamiento de la reserva {self.id_reserva}...")
        try:
            # Validación previa de cliente y servicio
            if not self.cliente.validar():
                raise ErrorReserva("El cliente asociado no es válido para procesar la reserva.")
            
            # Cálculo polimórfico del costo llamando al método de la subclase de servicio
            self.costo_calculado = self.servicio.calcular_costo(**self.kwargs_params)
            
        except ErrorServicio as es:
            # Encadenamiento de excepciones (raise ... from ...)
            logging.error(f"Error de servicio detectado en reserva {self.id_reserva}: {es}")
            raise ErrorReserva(f"Fallo al procesar el servicio para la reserva {self.id_reserva}") from es
        except Exception as ex:
            logging.error(f"Error inesperado al calcular costo en reserva {self.id_reserva}: {ex}")
            raise ErrorReserva("Error crítico de cálculo en la reserva.") from ex
        else:
            # Bloque ELSE: Se ejecuta únicamente si NO hubo excepciones
            self.estado = "CONFIRMADA"
            logging.info(f"Reserva {self.id_reserva} confirmada con éxito. Costo total: ${self.costo_calculado}")
        finally:
            # Bloque FINALLY: Se ejecuta siempre, ideal para auditoría o cierre de flujos
            logging.info(f"Operación de procesamiento finalizada para la reserva {self.id_reserva}. Estado actual: {self.estado}")

    def cancelar_reserva(self):
        """Permite cancelar una reserva existente aplicando controles de estado."""
        try:
            if self.estado == "CANCELADA":
                raise ErrorReserva(f"La reserva {self.id_reserva} ya se encontraba cancelada.")
            self.estado = "CANCELADA"
            logging.info(f"Reserva {self.id_reserva} cancelada exitosamente.")
        except Exception as e:
            logging.error(f"Error al intentar cancelar la reserva {self.id_reserva}: {e}")
            raise
            
# 8. SIMULACIÓN DE 10+ OPERACIONES COMPLETAS

def ejecutar_simulacion():
    """
    Simula más de 10 operaciones completas en Software FJ (creación de clientes,
    servicios, reservas válidas e inválidas), demostrando tolerancia a fallos
    y persistencia en el archivo de logs.
    """
    print("=" * 70)
    print(" INICIO DE SIMULACIÓN INTEGRAL - SOFTWARE FJ (SIN BASE DE DATOS) ".center(70, "="))
    print("=" * 70)

    # Listas internas para almacenamiento en memoria
    clientes_memoria = []
    servicios_memoria = []
    reservas_memoria = []

    # Operación 1: Registro correcto de un cliente
    print("\n[Op 1] Registro exitoso de Cliente:")
    try:
        c1 = Cliente("CLI-001", "Carlos Mendoza", "carlos.mendoza@softwarefj.com", "3104567890")
        clientes_memoria.append(c1)
        print(f"  -> Éxito: Cliente creado -> {c1.nombre} ({c1.correo})")
    except Exception as e:
        print(f"  -> Error: {e}")

    # Operación 2: Registro inválido de cliente (Correo incorrecto - Provoca Excepción controlada)
    print("\n[Op 2] Registro inválido de Cliente (Correo sin formato válido):")
    try:
        c_malo = Cliente("CLI-002", "Ana Perez", "correo_invalido_sin_arroba", "3201234567")
        clientes_memoria.append(c_malo)
    except ErrorCliente as ec:
        print(f"  -> Excepción capturada correctamente: {ec}")
        logging.warning(f"Intento fallido de registro de cliente atrapado: {ec}")

    # Operación 3: Creación correcta de segundo cliente
    print("\n[Op 3] Registro exitoso de segundo Cliente:")
    try:
        c2 = Cliente("CLI-003", "Lucía Gómez", "lucia.gomez@softwarefj.com", "3159876543")
        clientes_memoria.append(c2)
        print(f"  -> Éxito: Cliente creado -> {c2.nombre}")
    except Exception as e:
        print(f"  -> Error: {e}")

    # Operación 4: Creación correcta de Servicio 1 (Reserva de Sala)
    print("\n[Op 4] Creación de Servicio de Reserva de Sala:")
    try:
        s1 = ReservaSala("SRV-101", "Sala Ejecutiva Alpha", 100.0, 12)
        servicios_memoria.append(s1)
        print(f"  -> Éxito: {s1.describir_servicio()}")
    except Exception as e:
        print(f"  -> Error: {e}")

    # Operación 5: Creación correcta de Servicio 2 (Alquiler de Equipos)
    print("\n[Op 5] Creación de Servicio de Alquiler de Equipos:")
    try:
        s2 = ReservaSala("SRV-102", "Kit de Desarrollo VR", 80.0, 4) # Usando subclase
        servicios_memoria.append(s2)
        print(f"  -> Éxito: {s2.describir_servicio()}")
    except Exception as e:
        print(f"  -> Error: {e}")

    # Operación 6: Creación correcta de Servicio 3 (Asesoría Especializada)
    print("\n[Op 6] Creación de Servicio de Asesoría Especializada:")
    try:
        s3 = AsesoriaEspecializada("SRV-103", "Arquitectura Microservicios", 250.0, "Senior")
        servicios_memoria.append(s3)
        print(f"  -> Éxito: {s3.describir_servicio()}")
    except Exception as e:
        print(f"  -> Error: {e}")

    # Operación 7: Creación de Servicio con parámetro inválido (Tarifa negativa)
    print("\n[Op 7] Creación de servicio con tarifa negativa (Excepción controlada):")
    try:
        s_malo = AsesoriaEspecializada("SRV-104", "Servicio Fallido", -50.0, "Junior")
    except ErrorServicio as es:
        print(f"  -> Excepción capturada correctamente: {es}")

    # Operación 8: Reserva exitosa con parámetros válidos (Sala + Horas + Proyector)
    print("\n[Op 8] Procesamiento de Reserva Exitosa (Sala):")
    try:
        reserva1 = Reserva(clientes_memoria[0], servicios_memoria[0], horas=4, incluir_proyector=True, descuento_porcentaje=10.0)
        reserva1.procesar_reserva()
        reservas_memoria.append(reserva1)
        print(f"  -> Éxito: Reserva {reserva1.id_reserva} procesada. Estado: {reserva1.estado}, Costo Total: ${reserva1.costo_calculado}")
    except Exception as e:
        print(f"  -> Error: {e}")

    # Operación 9: Reserva exitosa con Asesoría Especializada
    print("\n[Op 9] Procesamiento de Reserva Exitosa (Asesoría):")
    try:
        reserva2 = Reserva(clientes_memoria[1], servicios_memoria[2], sesiones=3, impuestos=19.0)
        reserva2.procesar_reserva()
        reservas_memoria.append(reserva2)
        print(f"  -> Éxito: Reserva {reserva2.id_reserva} procesada. Estado: {reserva2.estado}, Costo Total: ${reserva2.costo_calculado}")
    except Exception as e:
        print(f"  -> Error: {e}")

    # Operación 10: Intento de reserva fallido por parámetros de servicio incorrectos (Horas negativas)
    print("\n[Op 10] Intento de reserva fallido (Horas de sala inválidas - Prueba try/except/finally):")
    try:
        reserva_fallida = Reserva(clientes_memoria[0], servicios_memoria[0], horas=-2)
        reserva_fallida.procesar_reserva()
    except ErrorReserva as er:
        print(f"  -> Excepción personalizada y encadenada atrapada con éxito: {er}")

    # Operación 11: Cancelación controlada de una reserva existente
    print("\n[Op 11] Cancelación de reserva activa:")
    try:
        print(f"  -> Estado previo de reserva {reservas_memoria[0].id_reserva}: {reservas_memoria[0].estado}")
        reservas_memoria[0].cancelar_reserva()
        print(f"  -> Estado posterior: {reservas_memoria[0].estado}")
    except Exception as e:
        print(f"  -> Error al cancelar: {e}")

    print("\n" + "=" * 70)
    print(f" RESUMEN FINAL: {len(clientes_memoria)} clientes registrados, {len(servicios_memoria)} servicios activos, {len(reservas_memoria)} reservas procesadas. ".center(70, "="))
    print(" Todos los eventos y excepciones han sido registrados en el archivo 'software_fj.log'.")
    print("=" * 70)

if __name__ == "__main__":
    ejecutar_simulacion()


