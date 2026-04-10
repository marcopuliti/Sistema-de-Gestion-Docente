"""
Management command para sincronizar Carreras y Planes de Estudio
desde la base de datos externa de horarios.

Uso:
    python manage.py sync_carreras
    python manage.py sync_carreras --dry-run     # solo muestra qué haría
    python manage.py sync_carreras --schema      # muestra el schema de la DB externa
"""
from django.core.management.base import BaseCommand
from django.db import connections


# ─── Ajustá estos nombres según el output de explorar_db.py ───────────────────
# Si las tablas tienen nombres distintos, actualizalos aquí:
TABLA_CARRERAS = 'carreras'
TABLA_PLANES = 'planes'           # puede ser 'planes_estudio', 'plan_estudio', etc.

# Columnas de la tabla de carreras (ajustar según schema real):
COL_CARRERA_CODIGO = 'codigo'
COL_CARRERA_NOMBRE = 'nombre'

# Columnas de la tabla de planes (ajustar según schema real):
COL_PLAN_CODIGO = 'codigo'
COL_PLAN_CARRERA = 'id_carrera'   # FK a carreras
COL_PLAN_NOMBRE = 'nombre'
# ──────────────────────────────────────────────────────────────────────────────


class Command(BaseCommand):
    help = 'Sincroniza Carreras y Planes de Estudio desde la DB de horarios'

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run', action='store_true',
            help='Muestra qué se importaría sin guardar nada'
        )
        parser.add_argument(
            '--schema', action='store_true',
            help='Muestra las tablas y columnas de la DB externa y sale'
        )

    def handle(self, *args, **options):
        from apps.docentes.models import Carrera, PlanEstudio

        try:
            conn = connections['horarios_db']
            cursor = conn.cursor()
        except Exception as e:
            self.stderr.write(self.style.ERROR(f'No se pudo conectar a horarios_db: {e}'))
            return

        # ── Modo schema explorer ──────────────────────────────────────────────
        if options['schema']:
            self._show_schema(cursor)
            return

        dry = options['dry_run']
        if dry:
            self.stdout.write(self.style.WARNING('Modo DRY-RUN — no se guardará nada'))

        # ── Sincronizar Carreras ──────────────────────────────────────────────
        try:
            cursor.execute(f'SELECT * FROM "{TABLA_CARRERAS}" LIMIT 1')
            cols = [d[0] for d in cursor.description]
            self.stdout.write(f'Columnas de {TABLA_CARRERAS}: {cols}')

            cursor.execute(f'SELECT * FROM "{TABLA_CARRERAS}"')
            filas = cursor.fetchall()
        except Exception as e:
            self.stderr.write(self.style.ERROR(
                f'Error leyendo tabla "{TABLA_CARRERAS}": {e}\n'
                f'Ejecutá: python manage.py sync_carreras --schema\n'
                f'para ver el schema y ajustar las constantes en este archivo.'
            ))
            return

        creadas = actualizadas = 0
        id_map = {}  # id_externo → objeto Carrera local

        for fila in filas:
            row = dict(zip(cols, fila))
            codigo = str(row.get(COL_CARRERA_CODIGO, row.get('id', ''))).strip()
            nombre = str(row.get(COL_CARRERA_NOMBRE, '')).strip()
            id_externo = row.get('id', codigo)

            if not codigo:
                continue

            if not dry:
                obj, created = Carrera.objects.update_or_create(
                    codigo=codigo,
                    defaults={'nombre': nombre, 'activa': True}
                )
                id_map[id_externo] = obj
                if created:
                    creadas += 1
                else:
                    actualizadas += 1
            else:
                self.stdout.write(f'  Carrera: {codigo} — {nombre}')

        if not dry:
            self.stdout.write(self.style.SUCCESS(
                f'Carreras: {creadas} creadas, {actualizadas} actualizadas'
            ))

        # ── Sincronizar Planes ────────────────────────────────────────────────
        try:
            cursor.execute(f'SELECT * FROM "{TABLA_PLANES}" LIMIT 1')
            cols_p = [d[0] for d in cursor.description]
            self.stdout.write(f'Columnas de {TABLA_PLANES}: {cols_p}')

            cursor.execute(f'SELECT * FROM "{TABLA_PLANES}"')
            filas_p = cursor.fetchall()
        except Exception as e:
            self.stderr.write(self.style.WARNING(
                f'No se pudo leer la tabla de planes "{TABLA_PLANES}": {e}\n'
                f'Solo se importaron las carreras.'
            ))
            return

        creados_p = actualizados_p = 0

        for fila in filas_p:
            row = dict(zip(cols_p, fila))
            codigo_plan = str(row.get(COL_PLAN_CODIGO, row.get('id', ''))).strip()
            nombre_plan = str(row.get(COL_PLAN_NOMBRE, '')).strip()
            id_carrera_ext = row.get(COL_PLAN_CARRERA)

            if not codigo_plan:
                continue

            if dry:
                self.stdout.write(f'  Plan: {codigo_plan} — {nombre_plan} (carrera_id={id_carrera_ext})')
                continue

            # Buscar carrera local
            carrera_local = id_map.get(id_carrera_ext)
            if not carrera_local:
                # Intentar por código directamente
                try:
                    carrera_local = Carrera.objects.get(codigo=str(id_carrera_ext))
                except Carrera.DoesNotExist:
                    self.stderr.write(f'  ⚠ Plan {codigo_plan}: carrera {id_carrera_ext} no encontrada, se omite')
                    continue

            obj, created = PlanEstudio.objects.update_or_create(
                carrera=carrera_local,
                codigo=codigo_plan,
                defaults={'nombre': nombre_plan, 'vigente': True}
            )
            if created:
                creados_p += 1
            else:
                actualizados_p += 1

        if not dry:
            self.stdout.write(self.style.SUCCESS(
                f'Planes: {creados_p} creados, {actualizados_p} actualizados'
            ))

    def _show_schema(self, cursor):
        cursor.execute("""
            SELECT table_name FROM information_schema.tables
            WHERE table_schema='public' ORDER BY table_name
        """)
        tablas = [r[0] for r in cursor.fetchall()]
        self.stdout.write(self.style.SUCCESS(f'\nTablas: {tablas}\n'))
        for tabla in tablas:
            cursor.execute(f"""
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_name='{tabla}' ORDER BY ordinal_position
            """)
            cols = cursor.fetchall()
            cursor.execute(f'SELECT * FROM "{tabla}" LIMIT 3')
            rows = cursor.fetchall()
            self.stdout.write(f'=== {tabla} ===')
            self.stdout.write(f'  Columnas: {[(c[0], c[1]) for c in cols]}')
            for r in rows:
                self.stdout.write(f'  {r}')
