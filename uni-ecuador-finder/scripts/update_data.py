import pandas as pd
import requests
import json
import os
import random

def update_universities_data():
    url = "https://www.datosabiertos.gob.ec/dataset/222c7e1c-91d2-4fbc-bc5d-02a44c05a7ec/resource/d3d96cd5-104f-49b3-ba3e-9e4003b0a13e/download/base_oferta_academica_ies.xlsx"
    file_path = "oferta_academica.xlsx"
    output_path = "data/universidades.json"

    # Coordenadas base por ciudad/provincia
    coords_map = {
        "QUITO": {"lat": -0.1807, "lng": -78.4678},
        "GUAYAQUIL": {"lat": -2.1710, "lng": -79.9224},
        "CUENCA": {"lat": -2.9001, "lng": -79.0059},
        "PICHINCHA": {"lat": -0.1807, "lng": -78.4678},
        "GUAYAS": {"lat": -2.1710, "lng": -79.9224},
        "AZUAY": {"lat": -2.9001, "lng": -79.0059},
        "MANABI": {"lat": -1.0546, "lng": -80.4544},
        "LOJA": {"lat": -3.9931, "lng": -79.2042}
    }

    print("Descargando dataset de SENESCYT...")
    response = requests.get(url)
    with open(file_path, 'wb') as f:
        f.write(response.content)

    print("Procesando datos...")
    df = pd.read_excel(file_path)

    # Limpieza de nombres de columnas (quitar espacios)
    df.columns = [c.strip() for c in df.columns]

    # Agrupar por Universidad para consolidar carreras
    universidades = []
    grouped = df.groupby('NOMBRE DE LA INSTITUCIÓN')

    for name, group in grouped:
        tipo_finan = str(group['TIPO DE FINANCIAMIENTO'].iloc[0]).upper()
        tipo = "Pública" if "PÚBLICA" in tipo_finan else "Privada"
        if "INSTITUTO" in name.upper():
            tipo = "Instituto Tecnológico"

        provincia = str(group['PROVINCIA'].iloc[0]).upper()
        ciudad = "Quito" if "PICHINCHA" in provincia else ("Guayaquil" if "GUAYAS" in provincia else ("Cuenca" if "AZUAY" in provincia else provincia.capitalize()))
        
        # Coordenadas con leve dispersión (jitter) para que no se solapen
        base_coords = coords_map.get(provincia, {"lat": -1.8312, "lng": -78.1834})
        lat = base_coords['lat'] + random.uniform(-0.01, 0.01)
        lng = base_coords['lng'] + random.uniform(-0.01, 0.01)

        carreras = sorted(list(group['NOMBRE DE LA CARRERA'].unique()))

        uni_obj = {
            "id": len(universidades) + 1,
            "nombre": name,
            "tipo": tipo,
            "ciudad": ciudad,
            "lat": lat,
            "lng": lng,
            "carreras": carreras,
            "fechaExamen": "Consultar cronograma SENESCYT 2026",
            "costoReferencial": "Gratuito" if tipo == "Pública" else "Variable según carrera",
            "calificacionMinima": "Referencial: 750+ puntos",
            "sitioWeb": "https://www.senescyt.gob.ec",
            "telefono": "Consultar en portal oficial",
            "salarioPromedio": "$800 - $1200 est.",
            "ofertaLaboral": "Demanda media-alta"
        }
        universidades.append(uni_obj)

    # Guardar JSON
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(universidades, f, ensure_ascii=False, indent=2)

    print(f"Éxito: {len(universidades)} instituciones procesadas.")

if __name__ == "__main__":
    update_universities_data()