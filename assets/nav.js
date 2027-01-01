// Índice lateral con el árbol de todo el sitio. Cada página lo carga con una ruta relativa
// (<script src="../assets/nav.js" defer>), así que funciona igual en Pages que abriendo el repo
// descargado. Su aspecto está en estilo.css. Recuerda las ramas abiertas, el scroll y si la barra está plegada. Para añadir una página, añade su nodo a ARBOL: [título, ruta desde la raíz, hijos].
(() => {
  const ARBOL = [
    ["Inicio", "index.html"],
    ["Presentación", "00-presentacion/index.html", [
      ["01 · Quién soy", "00-presentacion/temas/01-quien-soy.html"],
      ["02 · Cómo funciona la asignatura", "00-presentacion/temas/02-como-funciona-la-asignatura.html"],
      ["03 · Git y GitHub", "00-presentacion/temas/03-git-y-github.html"],
      ["04 · Docker", "00-presentacion/temas/04-docker.html"],
      ["05 · IA: local o en la nube", "00-presentacion/temas/05-ia.html"],
      ["06 · Primer commit", "00-presentacion/temas/06-primer-commit.html"],
      ["07 · Hackea el ranking", "00-presentacion/temas/07-hackea-el-ranking.html"],
      ["08 · Cómo se corrige tu entrega", "00-presentacion/temas/08-como-se-corrige.html"],
    ]],
    ["Fundamentos", "00-fundamentos/index.html", [
      ["01 · Git", "00-fundamentos/01-git/index.html", [
        ["Temas", "00-fundamentos/01-git/index.html#temas", [
          ["Git 1 · Modelo y commits", "00-fundamentos/01-git/temas/01-modelo-y-commits.html"],
          ["Git 2 · Ramas y fusiones", "00-fundamentos/01-git/temas/02-ramas-y-fusiones.html"],
          ["Git 3 · Remotos y reescribir historia", "00-fundamentos/01-git/temas/03-remotos-y-reescribir-historia.html"],
          ["Git 4 · Deshacer y seguridad", "00-fundamentos/01-git/temas/04-deshacer-y-seguridad.html"],
        ]],
        ["Ejercicios", "00-fundamentos/01-git/index.html#ejercicios", [
          ["E1 · Identidad y commits atómicos", "00-fundamentos/01-git/ejercicios/e1.html"],
          ["E2 · .gitignore", "00-fundamentos/01-git/ejercicios/e2.html"],
          ["E3 · Fusiones", "00-fundamentos/01-git/ejercicios/e3.html"],
          ["E4 · Conflicto", "00-fundamentos/01-git/ejercicios/e4.html"],
          ["E5 · Rebase", "00-fundamentos/01-git/ejercicios/e5.html"],
          ["E6 · Rebase interactivo", "00-fundamentos/01-git/ejercicios/e6.html"],
          ["E7 · Revert", "00-fundamentos/01-git/ejercicios/e7.html"],
          ["E8 · Secreto filtrado", "00-fundamentos/01-git/ejercicios/e8.html"],
        ]],
      ]],
      ["02 · Docker", "00-fundamentos/02-docker/index.html", [
        ["Temas", "00-fundamentos/02-docker/index.html#temas", [
          ["Docker 1 · Imágenes y contenedores", "00-fundamentos/02-docker/temas/01-imagenes-y-contenedores.html"],
          ["Docker 2 · Construir imágenes", "00-fundamentos/02-docker/temas/02-construir-imagenes.html"],
          ["Docker 3 · Datos y redes", "00-fundamentos/02-docker/temas/03-datos-y-redes.html"],
          ["Docker 4 · Compose y seguridad", "00-fundamentos/02-docker/temas/04-compose-y-seguridad.html"],
        ]],
        ["Ejercicios", "00-fundamentos/02-docker/index.html#ejercicios", [
          ["E1 · Ciclo de vida", "00-fundamentos/02-docker/ejercicios/e1.html"],
          ["E2 · Tu primera imagen", "00-fundamentos/02-docker/ejercicios/e2.html"],
          ["E3 · Capas, caché y .dockerignore", "00-fundamentos/02-docker/ejercicios/e3.html"],
          ["E4 · El secreto de la capa", "00-fundamentos/02-docker/ejercicios/e4.html"],
          ["E5 · Datos que sobreviven", "00-fundamentos/02-docker/ejercicios/e5.html"],
          ["E6 · Red y puertos", "00-fundamentos/02-docker/ejercicios/e6.html"],
          ["E7 · Tu primer compose", "00-fundamentos/02-docker/ejercicios/e7.html"],
          ["E8 · Auditar un compose", "00-fundamentos/02-docker/ejercicios/e8.html"],
        ]],
      ]],
      ["03 · API REST", "00-fundamentos/03-api-rest/index.html", [
        ["Temas", "00-fundamentos/03-api-rest/index.html#temas", [
          ["API 1 · REST es HTTP", "00-fundamentos/03-api-rest/temas/01-rest-es-http.html"],
          ["API 2 · Diseñar y construir", "00-fundamentos/03-api-rest/temas/02-disenar-y-construir.html"],
          ["API 3 · Buenas prácticas", "00-fundamentos/03-api-rest/temas/03-buenas-practicas.html"],
          ["API 4 · Seguridad", "00-fundamentos/03-api-rest/temas/04-seguridad.html"],
        ]],
        ["Ejercicios", "00-fundamentos/03-api-rest/index.html#ejercicios", [
          ["E1 · HTTP a mano", "00-fundamentos/03-api-rest/ejercicios/e1.html"],
          ["E2 · Diseña el contrato", "00-fundamentos/03-api-rest/ejercicios/e2.html"],
          ["E3 · Primera implementación", "00-fundamentos/03-api-rest/ejercicios/e3.html"],
          ["E4 · Escribir bien", "00-fundamentos/03-api-rest/ejercicios/e4.html"],
          ["E5 · Tres lenguajes, una API", "00-fundamentos/03-api-rest/ejercicios/e5.html"],
          ["E6 · Errores que ayudan", "00-fundamentos/03-api-rest/ejercicios/e6.html"],
          ["E7 · Listas grandes y escrituras a la vez", "00-fundamentos/03-api-rest/ejercicios/e7.html"],
          ["E8 · Una API que se defiende", "00-fundamentos/03-api-rest/ejercicios/e8.html"],
        ]],
      ]],
      ["04 · Terraform y AWS", "00-fundamentos/04-iac/index.html", [
        ["Temas", "00-fundamentos/04-iac/index.html#temas", [
          ["IaC 1 · La nube en tu portátil", "00-fundamentos/04-iac/temas/01-la-nube-en-tu-portatil.html"],
          ["IaC 2 · Terraform", "00-fundamentos/04-iac/temas/02-terraform.html"],
          ["IaC 3 · Redes y servidores", "00-fundamentos/04-iac/temas/03-redes-y-servidores.html"],
          ["IaC 4 · Seguridad de la infraestructura", "00-fundamentos/04-iac/temas/04-seguridad-de-la-infraestructura.html"],
        ]],
        ["Ejercicios", "00-fundamentos/04-iac/index.html#ejercicios", [
          ["E1 · A mano, una vez", "00-fundamentos/04-iac/ejercicios/e1.html"],
          ["E2 · Inventario de una cuenta", "00-fundamentos/04-iac/ejercicios/e2.html"],
          ["E3 · De la CLI al código", "00-fundamentos/04-iac/ejercicios/e3.html"],
          ["E4 · Variables y deriva", "00-fundamentos/04-iac/ejercicios/e4.html"],
          ["E5 · Un laboratorio completo", "00-fundamentos/04-iac/ejercicios/e5.html"],
          ["E6 · Un módulo, dos laboratorios", "00-fundamentos/04-iac/ejercicios/e6.html"],
          ["E7 · Auditar los permisos", "00-fundamentos/04-iac/ejercicios/e7.html"],
          ["E8 · Corregir en el código", "00-fundamentos/04-iac/ejercicios/e8.html"],
        ]],
      ]],
    ]],
    ["RA1 · Hacking ético", "01-hacking-etico/index.html", [
      ["01 · Ética y alcance", "01-hacking-etico/01-etica-y-alcance/index.html", [
        ["Temas", "01-hacking-etico/01-etica-y-alcance/index.html#temas", [
          ["Ética 1 · Conceptos básicos del hacking ético", "01-hacking-etico/01-etica-y-alcance/temas/01-conceptos-basicos.html"],
          ["Ética 2 · Ley y ética profesional", "01-hacking-etico/01-etica-y-alcance/temas/02-ley-y-etica-profesional.html"],
          ["Ética 3 · Tipos de auditoría", "01-hacking-etico/01-etica-y-alcance/temas/03-tipos-de-auditoria.html"],
          ["Ética 4 · Autorización y alcance", "01-hacking-etico/01-etica-y-alcance/temas/04-autorizacion-y-alcance.html"],
        ]],
        ["Ejercicios", "01-hacking-etico/01-etica-y-alcance/index.html#ejercicios", [
          ["E1 · Definir el alcance y comprobarlo con una API", "01-hacking-etico/01-etica-y-alcance/ejercicios/e1.html"],
        ]],
      ]],
      ["02 · Vulnerabilidades", "01-hacking-etico/02-vulnerabilidades/index.html", [
        ["Temas", "01-hacking-etico/02-vulnerabilidades/index.html#temas", [
          ["Vulnerabilidades 1 · Propiedades de la seguridad", "01-hacking-etico/02-vulnerabilidades/temas/01-propiedades.html"],
          ["Vulnerabilidades 2 · Tipos de vulnerabilidades", "01-hacking-etico/02-vulnerabilidades/temas/02-tipos-de-vulnerabilidades.html"],
          ["Vulnerabilidades 3 · Gravedad y prioridad", "01-hacking-etico/02-vulnerabilidades/temas/03-gravedad-y-prioridad.html"],
          ["Vulnerabilidades 4 · Documentar una vulnerabilidad", "01-hacking-etico/02-vulnerabilidades/temas/04-documentar-una-vulnerabilidad.html"],
          ["Caso real · PHP2Shell", "01-hacking-etico/02-vulnerabilidades/temas/05-php2shell.html"],
        ]],
        ["Ejercicios", "01-hacking-etico/02-vulnerabilidades/index.html#ejercicios", [
          ["E1 · Priorizar vulnerabilidades y actualizar un servicio", "01-hacking-etico/02-vulnerabilidades/ejercicios/e1.html"],
          ["E2 · Encontrar y corregir los fallos de una API", "01-hacking-etico/02-vulnerabilidades/ejercicios/e2.html"],
        ]],
      ]],
      ["03 · Ataques", "01-hacking-etico/03-ataques/index.html", [
        ["Temas", "01-hacking-etico/03-ataques/index.html#temas", [
          ["Ataques 1 · Fases de un ataque", "01-hacking-etico/03-ataques/temas/01-fases-de-un-ataque.html"],
          ["Ataques 2 · Tipos de ataques", "01-hacking-etico/03-ataques/temas/02-tipos-de-ataques.html"],
          ["Ataques 3 · ClearNet, Deep Web y Dark Web", "01-hacking-etico/03-ataques/temas/03-clearnet-deep-dark-web.html"],
        ]],
        ["Ejercicios", "01-hacking-etico/03-ataques/index.html#ejercicios", [
          ["E1 · Detectar ataques en un registro", "01-hacking-etico/03-ataques/ejercicios/e1.html"],
        ]],
      ]],
      ["04 · Monitorización", "01-hacking-etico/04-monitorizacion/index.html", [
        ["Temas", "01-hacking-etico/04-monitorizacion/index.html#temas", [
          ["Monitorización 1 · Tipos de herramientas", "01-hacking-etico/04-monitorizacion/temas/01-tipos-de-herramientas.html"],
          ["Monitorización 2 · Detección con IDS y SIEM", "01-hacking-etico/04-monitorizacion/temas/02-deteccion-con-ids-y-siem.html"],
          ["Monitorización 3 · Elegir herramientas según la organización", "01-hacking-etico/04-monitorizacion/temas/03-elegir-herramientas.html"],
        ]],
        ["Ejercicios", "01-hacking-etico/04-monitorizacion/index.html#ejercicios", [
          ["E1 · Escribir una regla de Suricata", "01-hacking-etico/04-monitorizacion/ejercicios/e1.html"],
          ["E2 · Elegir las herramientas de monitorización de un hospital", "01-hacking-etico/04-monitorizacion/ejercicios/e2.html"],
        ]],
      ]],
      ["Entrega del RA1", "01-hacking-etico/index.html#entrega"],
    ]],
    ["RA2 · Redes inalámbricas", "02-redes-inalambricas/index.html", [
      ["01 · Cómo funciona una Wi-Fi", "02-redes-inalambricas/01-como-funciona-una-wifi/index.html", [
        ["Temas", "02-redes-inalambricas/01-como-funciona-una-wifi/index.html#temas", [
          ["Wi-Fi 1 · Puntos de acceso, canales y clientes", "02-redes-inalambricas/01-como-funciona-una-wifi/temas/01-puntos-de-acceso-canales-y-clientes.html"],
          ["Wi-Fi 2 · Modos de la tarjeta: infraestructura, ad-hoc y monitor", "02-redes-inalambricas/01-como-funciona-una-wifi/temas/02-modos-de-la-tarjeta.html"],
          ["Wi-Fi 3 · Leer una captura de tráfico", "02-redes-inalambricas/01-como-funciona-una-wifi/temas/03-leer-una-captura.html"],
        ]],
        ["Ejercicios", "02-redes-inalambricas/01-como-funciona-una-wifi/index.html#ejercicios", [
          ["E1 · Inventariar las redes de un hospital", "02-redes-inalambricas/01-como-funciona-una-wifi/ejercicios/e1.html"],
        ]],
      ]],
      ["02 · Atacar y proteger una Wi-Fi", "02-redes-inalambricas/02-atacar-y-proteger-una-wifi/index.html", [
        ["Temas", "02-redes-inalambricas/02-atacar-y-proteger-una-wifi/index.html#temas", [
          ["Seguridad Wi-Fi 1 · Cifrados: de la red abierta a WPA3", "02-redes-inalambricas/02-atacar-y-proteger-una-wifi/temas/01-cifrados-de-una-wifi.html"],
          ["Seguridad Wi-Fi 2 · Atacar una red WPA2 con una contraseña débil", "02-redes-inalambricas/02-atacar-y-proteger-una-wifi/temas/02-atacar-una-red-wpa2.html"],
          ["Seguridad Wi-Fi 3 · Proteger la red: WPA3, PMF y contraseñas", "02-redes-inalambricas/02-atacar-y-proteger-una-wifi/temas/03-proteger-la-red.html"],
        ]],
        ["Ejercicios", "02-redes-inalambricas/02-atacar-y-proteger-una-wifi/index.html#ejercicios", [
          ["E1 · Entrar en una red del hospital y protegerla", "02-redes-inalambricas/02-atacar-y-proteger-una-wifi/ejercicios/e1.html"],
        ]],
      ]],
      ["03 · Detectar ataques", "02-redes-inalambricas/03-detectar-ataques/index.html", [
        ["Temas", "02-redes-inalambricas/03-detectar-ataques/index.html#temas", [
          ["Detección Wi-Fi 1 · Señales de un ataque en el aire", "02-redes-inalambricas/03-detectar-ataques/temas/01-senales-de-un-ataque.html"],
          ["Detección Wi-Fi 2 · Escribir reglas de detección", "02-redes-inalambricas/03-detectar-ataques/temas/02-reglas-de-deteccion.html"],
        ]],
        ["Ejercicios", "02-redes-inalambricas/03-detectar-ataques/index.html#ejercicios", [
          ["E1 · Programar un detector de ataques Wi-Fi", "02-redes-inalambricas/03-detectar-ataques/ejercicios/e1.html"],
        ]],
      ]],
      ["04 · Otras redes inalámbricas e informe", "02-redes-inalambricas/04-otras-redes-e-informe/index.html", [
        ["Temas", "02-redes-inalambricas/04-otras-redes-e-informe/index.html#temas", [
          ["Auditoría inalámbrica 1 · Bluetooth, Zigbee y Matter", "02-redes-inalambricas/04-otras-redes-e-informe/temas/01-bluetooth-zigbee-y-matter.html"],
          ["Auditoría inalámbrica 2 · Tarjetas, mandos y otras radios", "02-redes-inalambricas/04-otras-redes-e-informe/temas/02-tarjetas-mandos-y-otras-radios.html"],
          ["Auditoría inalámbrica 3 · El informe de auditoría", "02-redes-inalambricas/04-otras-redes-e-informe/temas/03-el-informe-de-auditoria.html"],
        ]],
        ["Ejercicios", "02-redes-inalambricas/04-otras-redes-e-informe/index.html#ejercicios", [
          ["E1 · Escribir el informe de una auditoría inalámbrica", "02-redes-inalambricas/04-otras-redes-e-informe/ejercicios/e1.html"],
        ]],
      ]],
      ["Entrega del RA2", "02-redes-inalambricas/index.html#entrega"],
    ]],
    ["RA3 · Redes y sistemas", "03-redes-y-sistemas/index.html", [
      ["01 · Linux y redes", "03-redes-y-sistemas/01-linux-y-redes/index.html", [
        ["Temas", "03-redes-y-sistemas/01-linux-y-redes/index.html#temas", [
          ["Linux 1 · Terminal, ficheros y permisos", "03-redes-y-sistemas/01-linux-y-redes/temas/01-terminal-ficheros-y-permisos.html"],
          ["Linux 2 · Usuarios, procesos y servicios", "03-redes-y-sistemas/01-linux-y-redes/temas/02-usuarios-procesos-y-servicios.html"],
          ["Linux 3 · Direcciones, puertos y protocolos", "03-redes-y-sistemas/01-linux-y-redes/temas/03-direcciones-puertos-y-protocolos.html"],
        ]],
        ["Ejercicios", "03-redes-y-sistemas/01-linux-y-redes/index.html#ejercicios", [
          ["E1 · Revisar un servidor Linux", "03-redes-y-sistemas/01-linux-y-redes/ejercicios/e1.html"],
        ]],
      ]],
      ["02 · Reconocimiento e ingeniería social", "03-redes-y-sistemas/02-reconocimiento-e-ingenieria-social/index.html", [
        ["Temas", "03-redes-y-sistemas/02-reconocimiento-e-ingenieria-social/index.html#temas", [
          ["Reconocimiento 1 · Buscar en fuentes públicas", "03-redes-y-sistemas/02-reconocimiento-e-ingenieria-social/temas/01-buscar-en-fuentes-publicas.html"],
          ["Reconocimiento 2 · Ingeniería social y phishing", "03-redes-y-sistemas/02-reconocimiento-e-ingenieria-social/temas/02-ingenieria-social-y-phishing.html"],
          ["Reconocimiento 3 · Proteger el correo: SPF, DKIM y DMARC", "03-redes-y-sistemas/02-reconocimiento-e-ingenieria-social/temas/03-proteger-el-correo.html"],
        ]],
        ["Ejercicios", "03-redes-y-sistemas/02-reconocimiento-e-ingenieria-social/index.html#ejercicios", [
          ["E1 · Investigar un hospital con fuentes públicas", "03-redes-y-sistemas/02-reconocimiento-e-ingenieria-social/ejercicios/e1.html"],
        ]],
      ]],
      ["03 · Escaneo e inventario", "03-redes-y-sistemas/03-escaneo-e-inventario/index.html", [
        ["Temas", "03-redes-y-sistemas/03-escaneo-e-inventario/index.html#temas", [
          ["Escaneo 1 · Equipos y puertos con nmap", "03-redes-y-sistemas/03-escaneo-e-inventario/temas/01-equipos-y-puertos-con-nmap.html"],
          ["Escaneo 2 · Servicios, versiones y cuentas", "03-redes-y-sistemas/03-escaneo-e-inventario/temas/02-servicios-versiones-y-cuentas.html"],
          ["Escaneo 3 · De la versión a la vulnerabilidad", "03-redes-y-sistemas/03-escaneo-e-inventario/temas/03-de-la-version-a-la-vulnerabilidad.html"],
        ]],
        ["Ejercicios", "03-redes-y-sistemas/03-escaneo-e-inventario/index.html#ejercicios", [
          ["E1 · Programar el inventario de una red", "03-redes-y-sistemas/03-escaneo-e-inventario/ejercicios/e1.html"],
        ]],
      ]],
      ["04 · Interceptar y modificar tráfico", "03-redes-y-sistemas/04-interceptar-y-modificar-trafico/index.html", [
        ["Temas", "03-redes-y-sistemas/04-interceptar-y-modificar-trafico/index.html#temas", [
          ["Interceptar 1 · Leer tráfico con Wireshark", "03-redes-y-sistemas/04-interceptar-y-modificar-trafico/temas/01-leer-trafico-con-wireshark.html"],
          ["Interceptar 2 · Datos sensibles sin cifrar", "03-redes-y-sistemas/04-interceptar-y-modificar-trafico/temas/02-datos-sensibles-sin-cifrar.html"],
          ["Interceptar 3 · ARP y ataque de intermediario", "03-redes-y-sistemas/04-interceptar-y-modificar-trafico/temas/03-arp-y-ataque-de-intermediario.html"],
          ["Interceptar 4 · HTTPS y certificados", "03-redes-y-sistemas/04-interceptar-y-modificar-trafico/temas/04-https-y-certificados.html"],
        ]],
        ["Ejercicios", "03-redes-y-sistemas/04-interceptar-y-modificar-trafico/index.html#ejercicios", [
          ["E1 · Buscar datos sensibles en una captura", "03-redes-y-sistemas/04-interceptar-y-modificar-trafico/ejercicios/e1.html"],
          ["E2 · Modificar una conversación y protegerla", "03-redes-y-sistemas/04-interceptar-y-modificar-trafico/ejercicios/e2.html"],
        ]],
      ]],
      ["05 · Explotación y escalada de privilegios", "03-redes-y-sistemas/05-explotacion-y-escalada/index.html", [
        ["Temas", "03-redes-y-sistemas/05-explotacion-y-escalada/index.html#temas", [
          ["Explotación 1 · Buscar y entender un exploit", "03-redes-y-sistemas/05-explotacion-y-escalada/temas/01-buscar-y-entender-un-exploit.html"],
          ["Explotación 2 · Qué es Metasploit y cuándo se usa", "03-redes-y-sistemas/05-explotacion-y-escalada/temas/02-metasploit.html"],
          ["Explotación 3 · Escalada de privilegios en Linux", "03-redes-y-sistemas/05-explotacion-y-escalada/temas/03-escalada-de-privilegios-en-linux.html"],
          ["Explotación 4 · Actualizar y dar solo los permisos necesarios", "03-redes-y-sistemas/05-explotacion-y-escalada/temas/04-actualizar-y-dar-solo-los-permisos-necesarios.html"],
        ]],
        ["Ejercicios", "03-redes-y-sistemas/05-explotacion-y-escalada/index.html#ejercicios", [
          ["E1 · Entrar en un servidor sin actualizar", "03-redes-y-sistemas/05-explotacion-y-escalada/ejercicios/e1.html"],
          ["E2 · Llegar a administrador y cerrar el fallo", "03-redes-y-sistemas/05-explotacion-y-escalada/ejercicios/e2.html"],
        ]],
      ]],
      ["06 · Defensa y auditoría final", "03-redes-y-sistemas/06-defensa-y-auditoria-final/index.html", [
        ["Temas", "03-redes-y-sistemas/06-defensa-y-auditoria-final/index.html#temas", [
          ["Defensa 1 · Separar redes y filtrar conexiones", "03-redes-y-sistemas/06-defensa-y-auditoria-final/temas/01-separar-redes-y-filtrar-conexiones.html"],
          ["Defensa 2 · Qué rastro deja cada ataque", "03-redes-y-sistemas/06-defensa-y-auditoria-final/temas/02-que-rastro-deja-cada-ataque.html"],
          ["Defensa 3 · Ordenar y documentar los fallos", "03-redes-y-sistemas/06-defensa-y-auditoria-final/temas/03-ordenar-y-documentar-los-fallos.html"],
        ]],
        ["Ejercicios", "03-redes-y-sistemas/06-defensa-y-auditoria-final/index.html#ejercicios", [
          ["E1 · Auditar y proteger una red completa", "03-redes-y-sistemas/06-defensa-y-auditoria-final/ejercicios/e1.html"],
        ]],
      ]],
      ["Entrega del RA3", "03-redes-y-sistemas/index.html#entrega"],
    ]],
    ["RA4 · Sistemas comprometidos", "04-sistemas-comprometidos/index.html"],
    ["RA5 · Aplicaciones web", "05-aplicaciones-web/index.html"],
    ["Estado de las entregas", "entregas/index.html"],
    ["Glosario", "glosario/index.html"],
  ];

  const raiz = new URL("../", document.currentScript.src);
  // Pages sirve «carpeta/» como «carpeta/index.html»: las dos formas son la misma página.
  const pagina = (url) => url.origin + url.pathname.replace(/\/$/, "/index.html");

  const enlaces = [];
  const lista = (nodos) => {
    const ul = document.createElement("ul");
    for (const [titulo, ruta, hijos] of nodos) {
      const li = document.createElement("li");
      const a = document.createElement("a");
      a.href = new URL(ruta, raiz).href;
      a.textContent = titulo;
      enlaces.push(a);
      if (hijos) {
        const details = document.createElement("details");
        details.dataset.ruta = ruta;
        const summary = document.createElement("summary");
        summary.append(a);
        details.append(summary, lista(hijos));
        li.append(details);
      } else {
        li.append(a);
      }
      ul.append(li);
    }
    return ul;
  };
  const nav = document.createElement("nav");
  nav.id = "arbol";
  nav.setAttribute("aria-label", "Índice del curso");
  nav.append(lista(ARBOL));

  const boton = document.createElement("button");
  boton.id = "arbol-boton";
  boton.type = "button";
  boton.textContent = "Índice";
  boton.setAttribute("aria-controls", nav.id);
  boton.setAttribute("aria-expanded", "false");
  const abrir = (si) => {
    document.documentElement.classList.toggle("arbol-abierto", si);
    boton.setAttribute("aria-expanded", String(si));
  };
  boton.addEventListener("click", () => abrir(boton.getAttribute("aria-expanded") === "false"));
  document.addEventListener("keydown", (e) => e.key === "Escape" && abrir(false));
  document.addEventListener("click", (e) => !nav.contains(e.target) && e.target !== boton && abrir(false));
  // En el cajón, un enlace lo cierra (importa con las anclas de la misma página, que no recargan).
  nav.addEventListener("click", (e) => e.target.closest("a") && abrir(false));

  // Lo que se recuerda: ramas abiertas y scroll del índice durante la pestaña (sessionStorage),
  // y si la barra está plegada, también entre visitas (localStorage). Sin almacenamiento, el
  // índice funciona igual pero sin recordar nada.
  const leer = (almacen, clave) => { try { return window[almacen].getItem(clave); } catch { return null; } };
  const escribir = (almacen, clave, valor) => { try { window[almacen].setItem(clave, valor); } catch {} };

  // Plegar la barra fija (solo se ve con pantalla ancha; en estrecha el índice ya es un cajón).
  const plegar = document.createElement("button");
  plegar.id = "arbol-plegar";
  plegar.type = "button";
  plegar.setAttribute("aria-controls", nav.id);
  const plegado = (si) => {
    document.documentElement.classList.toggle("arbol-plegado", si);
    plegar.textContent = si ? "»" : "«";
    plegar.title = si ? "Desplegar el índice" : "Plegar el índice";
    plegar.setAttribute("aria-label", plegar.title);
    plegar.setAttribute("aria-expanded", String(!si));
  };
  plegado(leer("localStorage", "arbol-plegado") === "1");
  plegar.addEventListener("click", () => {
    const si = !document.documentElement.classList.contains("arbol-plegado");
    plegado(si);
    escribir("localStorage", "arbol-plegado", si ? "1" : "0");
  });

  document.body.append(nav, plegar, boton);

  let abiertas = [];
  try { abiertas = JSON.parse(leer("sessionStorage", "arbol-abiertas")) ?? []; } catch {}
  for (const d of nav.querySelectorAll("details")) if (abiertas.includes(d.dataset.ruta)) d.open = true;
  nav.scrollTop = Number(leer("sessionStorage", "arbol-scroll")) || 0;
  nav.addEventListener("toggle", () => escribir("sessionStorage", "arbol-abiertas",
    JSON.stringify([...nav.querySelectorAll("details[open]")].map((d) => d.dataset.ruta))), true);
  addEventListener("pagehide", () => escribir("sessionStorage", "arbol-scroll", String(nav.scrollTop)));
  // Las transiciones se activan después de colocar todo, para que nada se anime al cargar.
  requestAnimationFrame(() => requestAnimationFrame(() => document.documentElement.classList.add("arbol-listo")));

  // Marca el enlace de la página actual: el de su ancla si lo hay, si no el de la página sin
  // ancla. Abre sus ramas y, solo si el scroll recuperado lo deja fuera de la vista, lo centra.
  // Se repite al navegar entre anclas.
  const marcar = () => {
    const aqui = new URL(location.href);
    const candidatos = enlaces.filter((a) => pagina(new URL(a.href)) === pagina(aqui));
    const elegido = candidatos.find((a) => a.hash && a.hash === aqui.hash)
      ?? candidatos.find((a) => !a.hash) ?? candidatos[0];
    for (const a of enlaces) a.removeAttribute("aria-current");
    if (!elegido) return;
    elegido.setAttribute("aria-current", "page");
    for (let d = elegido.closest("details"); d; d = d.parentElement.closest("details")) d.open = true;
    const caja = nav.getBoundingClientRect(), fila = elegido.getBoundingClientRect();
    if (fila.top < caja.top || fila.bottom > caja.bottom) nav.scrollTop += fila.top - caja.top - caja.height / 2;
  };
  marcar();
  addEventListener("hashchange", marcar);
})();
