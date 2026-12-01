**Búsqueda anidada de hiperparámetros del Random Forest**

| Árboles | Profundidad | Hoja mínima | Rasgos por división | F1 (media ± DE) | Ajuste (s) | Elegida |
|---|---|---|---|---|---|---|
| 100 | 25 | 10 | 30 % | 0,9900 ± 0,0002 | 31 | 5 de 5 |
| 100 | 15 | 30 | 30 % | 0,9881 ± 0,0002 | 36 | 0 de 5 |
| 200 | 25 | 30 | √n | 0,9879 ± 0,0002 | 33 | 0 de 5 |
| 200 | 15 | 30 | √n | 0,9879 ± 0,0002 | 29 | 0 de 5 |
| 100 | 25 | 30 | √n | 0,9878 ± 0,0003 | 17 | 0 de 5 |
| 200 | 25 | 100 | 30 % | 0,9846 ± 0,0002 | 66 | 0 de 5 |
| 100 | 15 | 100 | 30 % | 0,9846 ± 0,0003 | 32 | 0 de 5 |
| 100 | 15 | 100 | √n | 0,9841 ± 0,0003 | 18 | 0 de 5 |
| 200 | 25 | 100 | √n | 0,9841 ± 0,0004 | 31 | 0 de 5 |
| 100 | 25 | 100 | √n | 0,9841 ± 0,0003 | 15 | 0 de 5 |

*10 de las 24 combinaciones del espacio (ParameterSampler), las mismas en los 5 pliegues externos agrupados por accesión; F1 de la validación interna GroupKFold(3).*
