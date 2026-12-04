"""
Este documento tiene las ciudades de chile para la una correcta validación del lugar a 
buscar en el clima
"""
# Clima

CIUDADES_CL = {
    # Arica y Parinacota
    "Arica", "Putre",
    # Tarapacá
    "Iquique", "Alto Hospicio", "Pozo Almonte",
    # Antofagasta
    "Antofagasta", "Calama", "Tocopilla", "Mejillones", "Taltal", "San Pedro De Atacama",
    # Atacama
    "Copiapo", "Vallenar", "Caldera", "Chañaral", "Diego De Almagro", "Huasco",
    # Coquimbo
    "La Serena", "Coquimbo", "Ovalle", "Illapel", "Vicuña", "Salamanca", "Los Vilos",
    # Valparaíso
    "Valparaiso", "Viña Del Mar", "Quilpue", "Villa Alemana", "San Antonio", "Quillota",
    "Los Andes", "San Felipe", "La Calera", "Limache", "Concon", "Quintero", "Llaillay",
    "Cartagena", "Casablanca", "La Ligua", "Cabildo", "Hanga Roa",
    # Metropolitana
    "Santiago", "Puente Alto", "Maipu", "La Florida", "Las Condes", "San Bernardo",
    "Peñalolen", "Pudahuel", "La Pintana", "El Bosque", "Ñuñoa", "Cerro Navia",
    "Recoleta", "Renca", "Conchali", "La Granja", "Estacion Central", "Quilicura",
    "Providenica", "Pedro Aguirre Cerda", "Lo Espejo", "Macul", "Lo Prado",
    "Quinta Normal", "San Joaquin", "La Reina", "San Ramon", "La Cisterna", "Vitacura",
    "San Miguel", "Huechuraba", "Lo Barnechea", "Cerrillos", "Independencia",
    "Colina", "Melipilla", "Talagante", "Buin", "Paine", "Peñaflor", "Padre Hurtado",
    "Lampa", "Curacavi", "El Monte", "Isla De Maipo",
    # O'Higgins
    "Rancagua", "San Fernando", "Rengo", "Machali", "San Vicente De Tagua Tagua",
    "Santa Cruz", "Graneros", "Chimbarongo", "Pichilemu", "Requinoa", "Doñihue",
    # Maule
    "Talca", "Curico", "Linares", "Constitucion", "Cauquenes", "Molina", "Parral",
    "San Javier", "San Clemente", "Teno", "Longavi",
    # Ñuble
    "Chillan", "Chillan Viejo", "San Carlos", "Bulnes", "Coelemu", "Quirihue", "Yungay",
    # Biobío
    "Concepcion", "Talcahuano", "Los Angeles", "Coronel", "Hualpen", "Chiguayante",
    "San Pedro De La Paz", "Lota", "Tome", "Penco", "Lebu", "Curanilahue", "Mulchen",
    "Nacimiento", "Cañete", "Arauco", "Laja", "Yumbel", "Cabrero",
    # La Araucanía
    "Temuco", "Padre Las Casas", "Villarrica", "Angol", "Pucon", "Victoria", "Lautaro",
    "Nueva Imperial", "Traiguen", "Collipulli", "Loncoche", "Pitrufquen", "Carahue",
    # Los Ríos
    "Valdivia", "La Union", "Rio Bueno", "Panguipulli", "Paillaco", "Los Lagos",
    "San Jose De La Mariquina",
    # Los Lagos
    "Puerto Montt", "Osorno", "Castro", "Ancud", "Puerto Varas", "Quellon", "Calbuco",
    "Purranque", "Rio Negro", "Llanquihue", "Frutillar",
    # Aysén
    "Coyhaique", "Puerto Aysen", "Chile Chico", "Cochrane",
    # Magallanes
    "Punta Arenas", "Puerto Natales", "Porvenir", "Puerto Williams"
}

CONDICIONES_CLIMATICAS = {
    "Clear": "Despejado",
    "Partially": "Parcial", 
    "cloudy": "Nublado", 
    "Rain": "Lluvia", 
    "Snow": "Nevado", 
    "Overcast": "Cielo nublado",
    "Partially cloudy": "Parcialmente nublado",
    "Rain, Partially cloudy": "Lluvia, parcialmente nublado"
}

# Indicadores

MONEDAS = {
    "AED", "AFN", "ALL", "AMD", "ANG", "AOA", "ARS", "AUD", "AWG", "AZN",
    "BAM", "BBD", "BDT", "BGN", "BHD", "BIF", "BMD", "BND", "BOB", "BOV",
    "BRL", "BSD", "BTN", "BWP", "BYN", "BZD", "CAD", "CDF", "CHE", "CHF",
    "CHW", "CLF", "CLP", "CNY", "COP", "COU", "CRC", "CUP", "CVE", "CZK",
    "DJF", "DKK", "DOP", "DZD", "EGP", "ERN", "ETB", "EUR", "FJD", "FKP",
    "GBP", "GEL", "GHS", "GIP", "GMD", "GNF", "GTQ", "GYD", "HKD", "HNL",
    "HTG", "HUF", "IDR", "ILS", "INR", "IQD", "IRR", "ISK", "JMD", "JOD",
    "JPY", "KES", "KGS", "KHR", "KMF", "KPW", "KRW", "KWD", "KYD", "KZT",
    "LAK", "LBP", "LKR", "LRD", "LSL", "LYD", "MAD", "MDL", "MGA", "MKD",
    "MMK", "MNT", "MOP", "MRU", "MUR", "MVR", "MWK", "MXN", "MXV", "MYR",
    "MZN", "NAD", "NGN", "NIO", "NOK", "NPR", "NZD", "OMR", "PAB", "PEN",
    "PGK", "PHP", "PKR", "PLN", "PYG", "QAR", "RON", "RSD", "RUB", "RWF",
    "SAR", "SBD", "SCR", "SDG", "SEK", "SGD", "SHP", "SLE", "SOS", "SRD",
    "SSP", "STN", "SVC", "SYP", "SZL", "THB", "TJS", "TMT", "TND", "TOP",
    "TRY", "TTD", "TWD", "TZS", "UAH", "UGX", "USD", "USN", "UYI", "UYU",
    "UYW", "UZS", "VED", "VES", "VND", "VUV", "WST", "XAF", "XAG", "XAU",
    "XBA", "XBB", "XBC", "XBD", "XCD", "XCG", "XDR", "XOF", "XPD", "XPF",
    "XPT", "XSU", "XTS", "XUA", "XXX", "YER", "ZAR", "ZMW", "ZWG"
}


#Validaciones

def validacion_ciudad():
    while True:
        ciudad = input("Indique la ciudad o comuna que deseas medir: ")
        ciudad_valida = ciudad.title()
        for ciudad in CIUDADES_CL:
            if ciudad in ciudad_valida:
                return ciudad_valida

        if ciudad != ciudad_valida:
            print("Ciudad o Comuna no válida, intente nuevamente")        

def validacion_moneda():
    while True:
        moneda_base = input()
        moneda_valida = moneda_base.upper()
        for moneda in MONEDAS:
            if moneda in moneda_valida:
                return moneda_valida
        if moneda != moneda_valida:
            print("Sigla no válida, intente nuevamente")