# The Urban Transport Chronicles

Investigación independiente en transporte, movilidad y accesibilidad. Bogotá, 2011.

[Sitio web](https://goguerra.github.io/urban-transport-chronicles/) · [Estándar editorial](https://goguerra.github.io/urban-transport-chronicles/methods/editorial-standard.html) · [Protocolo reproducible](https://goguerra.github.io/urban-transport-chronicles/methods/research-protocol.html)

## Flujo de trabajo

```sh
python -m pip install -r scripts/editorial-requirements.txt
python scripts/new_research.py 2027-001 --title "Título provisional"
python scripts/check_research.py
```

La carpeta creada es un borrador local. No subir al repositorio archivos privados. Completar fuentes, datos permitidos, auditoría, resultados, cita y manifiesto; después de la aprobación editorial, actualizar estado, versión y catálogo.

```sh
python -m unittest discover -s scripts/tests -v
python scripts/check_research.py --reproduce --isolated
python scripts/build_catalog.py
quarto render
```

GitHub Actions valida las publicaciones y sus resultados numéricos antes de desplegar. La auditoría metodológica, visual y de derechos sigue siendo responsabilidad editorial.

Cada investigación contiene sus condiciones específicas de reutilización y cita; no se aplica una licencia global a los datos de terceros.
