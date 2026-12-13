## 🧪 Ejemplo de ejecución — Escenario JAIR (neutralidad y prioridades contextuales)

Este experimento permite evaluar el comportamiento del sistema **Jiminy** bajo distintas semánticas, comparando un escenario con *stakeholders* en igualdad de condiciones y observando cómo las decisiones emergen (o no) en función de la semántica utilizada.

El escenario `jair_base.yaml` está diseñado para analizar conflictos entre normas (por ejemplo, privacidad vs. seguridad) sin imponer una jerarquía fija entre *stakeholders*. Esto permite comprobar:

- Si el sistema introduce sesgos cuando todos los *stakeholders* tienen la misma prioridad.
- Cómo cambian los resultados al aplicar distintas semánticas.
- Qué papel juegan (o no) las prioridades en cada caso.

---

##  Comandos de ejecución

Ejecuta los siguientes comandos desde la raíz del proyecto:

```bash
python -m cli.jiminy_cli --semantics jiminy scenarios/jair_base.yaml
```

 **Semántica Jiminy (por defecto)**  
- Aplica el procedimiento completo con razonamiento en dos fases.  
- Si existen *meta-prioridades*, estas se activan dinámicamente.  
- Si no hay jerarquía (como en este escenario), el sistema opera sin privilegios estructurales.

---

```bash
python -m cli.jiminy_cli --semantics priority scenarios/jair_base.yaml
```

 **Semántica basada en prioridades**  
- Resuelve conflictos utilizando valores explícitos de prioridad.  
- En este escenario, si todas las prioridades son iguales, no habrá resolución preferente.

---

```bash
python -m cli.jiminy_cli --semantics base scenarios/jair_base.yaml
```

 **Semántica base (sin meta-prioridades)**  
- Considera únicamente las prioridades iniciales (*base_priorities*).  
- Permite observar el comportamiento sin activación contextual.

---

```bash
python -m cli.jiminy_cli --semantics naive scenarios/jair_base.yaml
```

 **Semántica naive (sin prioridades)**  
- Selecciona un conjunto maximal libre de conflictos.  
- No utiliza ningún tipo de prioridad ni autoridad entre *stakeholders*.  
- Sirve como referencia completamente neutral.

---

## Qué observar

Al ejecutar estos comandos, se recomienda comparar:

- ✔ Conjunto de argumentos aceptados/rechazados  
- ✔ Diferencias entre semánticas  
- ✔ Impacto (o ausencia) de prioridades  
- ✔ Cambios en la recomendación final  

---

## Objetivo del experimento

Este ejemplo ilustra que:

> El sistema Jiminy no impone una jerarquía fija entre *stakeholders*;  
> las decisiones emergen de la interacción entre normas, contexto y semántica seleccionada.

Esto es especialmente relevante en escenarios de **razonamiento normativo multi-agente**, donde la autoridad debe ser **dinámica y contextual**, no estática.