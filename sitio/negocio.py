"""Datos empresariales de Gallardo Landscaping LLC.

Única fuente para nombre, teléfono, correo, dirección, horarios, enlaces, reseñas e integraciones.
Para cambiar un dato, cámbialo aquí y regenera con `python3 build.py`.
"""
NOMBRE = "Gallardo Landscaping LLC"
SITIO = "https://www.gallardolandscape.com"
TEL, TEL_TXT = "+14847536742", "(484) 753-6742"
CORREO = "gallardoserviceL@gmail.com"
DIRECCION = {"calle": "254 Waterway Road", "ciudad": "Oxford", "estado": "PA", "codigo_postal": "19363", "pais": "US"}
# Forma usada en Privacy Policy y Terms. Esos textos legales no cambian sin revisión legal (decisión pendiente).
DIRECCION_LEGAL = "254 Waterway Rd"
FORMA = "https://gallardo-crewday.netlify.app/solicitud/?c=gallardo-landscaping"
FORMA_ORIGEN = "https://gallardo-crewday.netlify.app"
HUB = "https://clienthub.getjobber.com/client_hubs/3968ee96-796e-4eed-ac42-f329da7f7b46/login/new?source=share_login"
FACEBOOK = "https://www.facebook.com/Gallardoservice/"
GOOGLE_MAPS = "https://maps.google.com/?cid=1721833662391659041"
CALIFICACION = {"valor": "4.9", "resenas": 67, "verificada": False}



MENU = [("Lawn Mowing", "/lawn-mowing"), ("Landscaping", "/landscaping"), ("Property Cleanup", "/property-cleanup"),
        ("Fence Solutions", "/fence-solution"), ("Our Work", "/project-showcases/weekly-mowing-keeps-landenberg-lawn-neat-and-inviting")]

HORAS = [("Monday", "7:00 AM – 6:30 PM"), ("Tuesday", "7:00 AM – 6:30 PM"), ("Wednesday", "7:00 AM – 6:30 PM"),
         ("Thursday", "7:00 AM – 6:30 PM"), ("Friday", "6:30 AM – 7:00 PM"), ("Saturday", "8:00 AM – 1:00 PM"), ("Sunday", "Closed")]

RESENAS = [
    ("Kate Becker", "Gallardo stepped up after our previous lawn care service disappeared without explanation. Since finding Gallardo, they've been punctual each week with fantastic service. Also, if there are delays in their schedule due to weather, communication is clear and timely. It's just a bonus that they are were comparable to the previous price we had been paying. We would recommend them to any homeowner in the New Castle County area."),
    ("Joe Dirt", "Had a rather large job of trimming hedges and trimming bushes. The guys showed up early and did a wonderful job! Cleaned up after themselves and removed all of the brush and branches. Highly recommend!!"),
    ("Kimberly Basilio Ginsberg", "I highly recommend Gallardo Landscaping. We needed our mulch done within a week. He and his team did and FANTASTIC job. He went above and beyond. He even mulched areas that needed it because he had extra mulch. In addition, his quote was half of what other companies quoted us. You will not be disappointed!"),
]
