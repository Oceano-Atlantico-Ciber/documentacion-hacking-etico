# La web de citas del hospital.
FROM httpd:2.4.49

COPY sitio/ /srv/sitio/
RUN chmod 755 /srv/sitio/programas/pedir.sh

COPY web.conf conf/extra/web.conf
RUN echo "Include conf/extra/web.conf" >> conf/httpd.conf
