"""Capítulo 7: Evals, medir la calidad del agente antes de publicarlo.

Evaluamos el agente de compras de los capítulos anteriores con Strands Evals:

1. Task: una función decorada con @eval_task que crea un agente nuevo por cada caso
   (TracedHandler recoge las trazas para poder evaluar las tools usadas).
2. Cases: entradas, salida esperada y trayectoria esperada (qué tools debería llamar).
3. Evaluadores deterministas (sin LLM): ToolCalled comprueba que se llamó a una tool.
4. Evaluadores con LLM como juez: OutputEvaluator (rúbrica sobre la respuesta) y
   TrajectoryEvaluator (secuencia de tools). El juez usa el mismo ModelFactory.

Requiere: pip install strands-agents-evals

Docs: https://strandsagents.com/docs/user-guide/evals-sdk/quickstart/
"""

from strands import Agent
from strands_evals import Case, Experiment, TracedHandler, eval_task
from strands_evals.evaluators import OutputEvaluator, ToolCalled, TrajectoryEvaluator

from model_factory import ModelFactory
from tools import agregar_producto, aplicar_descuento


# 1. Task: un agente nuevo por caso, para que el carrito no se contamine entre casos
@eval_task(TracedHandler())
def tarea_carrito():
    return Agent(
        model=ModelFactory.create(),
        system_prompt=(
            "Eres un asistente de compras. Sigue siempre este orden en una sola "
            "ejecución:\n"
            "1. Llama a `agregar_producto` por cada artículo indicado.\n"
            "2. Revisa el total acumulado: si supera los 50 euros, llama a "
            "`aplicar_descuento(porcentaje=10)`. Si es de 50 euros o menos, no "
            "apliques descuento.\n"
            "3. Responde con un breve resumen del carrito."
        ),
        tools=[agregar_producto, aplicar_descuento],
        state={"carrito": [], "total": 0.0, "descuento_aplicado": False},
        callback_handler=None,
        context_manager="auto",
    )


# 2. Casos: uno por encima del umbral (con descuento) y otro por debajo (sin descuento)
casos = [
    Case[str, str](
        name="con-descuento",
        input="Agrega un teclado de 45.0 euros y un ratón de 25.0 euros.",
        expected_output="Total de 70 euros con un 10% de descuento aplicado (63 euros).",
        expected_trajectory=["agregar_producto", "agregar_producto", "aplicar_descuento"],
    ),
    Case[str, str](
        name="sin-descuento",
        input="Agrega un cable de 10.0 euros.",
        expected_output="Total de 10 euros, sin descuento.",
        expected_trajectory=["agregar_producto"],
    ),
]

# 3. Evaluadores: uno determinista y dos con LLM como juez
# (estan a cargo de determinar si los casos se ejecutan correctamente según la trayectoria y la salida esperada)
juez = ModelFactory.create()

evaluadores = [
    ToolCalled("agregar_producto"),
    OutputEvaluator(
        rubric=(
            "Puntúa 1.0 si la respuesta menciona el total correcto y el descuento solo "
            "cuando corresponde, según la salida esperada. Puntúa 0.0 si el total es "
            "incorrecto o aplica/omite el descuento de forma indebida."
        ),
        model=juez,
    ),
    TrajectoryEvaluator(
        rubric=(
            "Puntúa 1.0 si las tools llamadas coinciden con la trayectoria esperada. "
            "Puntúa 0.0 si falta una tool o se llama a una de más."
        ),
        model=juez,
    ),
]

# 4. Experimento: ejecuta cada caso contra la tarea y puntúa con cada evaluador
experimento = Experiment[str, str](cases=casos, evaluators=evaluadores)
informe = experimento.run_evaluations(tarea_carrito)

informe.display()

# display() muestra las filas colapsadas ("..."); aquí se imprime el motivo completo
for caso, puntaje, motivo in zip(informe.cases, informe.scores, informe.reasons):
    print(f"\n[{caso['name']} / {caso.get('evaluator')}] puntaje={puntaje:.2f}\n{motivo}")

# 5. Guardar el experimento (casos y evaluadores) y el informe (puntajes y motivos)
experimento.to_file("evaluacion_carrito")
informe.to_file("informe_carrito")
print("\nExperimento guardado en ./evaluacion_carrito.json")
print("Informe guardado en ./informe_carrito.json")
