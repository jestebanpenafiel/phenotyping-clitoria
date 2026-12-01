**Exactitud y costo de cada método**

| Método | IoU mediano [IC 95 %] | Entrenamiento (h) | Desarrollo (jornadas) | Inferencia por foto (s) |
|---|---|---|---|---|
| Reglas | 0,981 [0,980–0,984] | — | 2 | 9,9 |
| Random Forest | 0,983 [0,980–0,984] | 2,0 | 1 | 5,4 |
| U-Net | 0,981 [0,979–0,983] | 12,8 | 1 | 2,4 |
| SAM | 0,989 [0,987–0,990] | — | 0,5 | 9,9 |

*Inferencia: mediana en CPU sobre las 804 fotos. IoU frente a la referencia asistida en las 50 flores de prueba.*
