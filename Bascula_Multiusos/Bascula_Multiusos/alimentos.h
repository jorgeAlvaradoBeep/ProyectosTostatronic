/*
 * ============================================================
 *  ALIMENTOS DEL MODO COCINA  -  ARCHIVO GENERADO, NO EDITAR
 *  Desarrollado por Tostatronic - Ing. Jorge Alvarado
 * ============================================================
 *
 *  Lo escribe docs/herramientas/generar_alimentos.py. Para agregar o
 *  quitar alimentos, edita la lista de ese script y vuelve a correrlo.
 *
 *  Calorias (kcal) por cada 100 g de parte comestible, EN CRUDO.
 *  Fuente: USDA FoodData Central, base SR Legacy (abril de 2018),
 *  Departamento de Agricultura de los Estados Unidos (USDA). fdc.nal.usda.gov
 *  El numero FDC de cada alimento esta en docs/ALIMENTOS.md.
 *
 *  Cada alimento es [grupo, nombre, kcal por 100 g].
 *  100 alimentos, 2572 bytes.
 * ============================================================
 */

#pragma once
#include <Arduino.h>

#define ALIMENTOS_VERSION  "dd441db9"

const char ALIMENTOS_JSON[] PROGMEM = R"JSON({"v":"dd441db9","fuente":"USDA FoodData Central, base SR Legacy (abril de 2018)","organismo":"Departamento de Agricultura de los Estados Unidos (USDA)","sitio":"fdc.nal.usda.gov","grupos":["Carnes y aves","Pescados y mariscos","Huevo y lácteos","Cereales y leguminosas (secos)","Verduras","Frutas","Otros"],"a":[[0,"Pollo, pechuga sin piel",120],[0,"Pollo, pechuga con piel",172],[0,"Pollo, muslo sin piel",121],[0,"Pollo, muslo con piel",221],[0,"Pollo, pierna con piel",161],[0,"Pavo, pechuga sin piel",114],[0,"Pavo molido",148],[0,"Res molida 80/20",254],[0,"Res molida 90/10",176],[0,"Res, bistec de pulpa (magro)",124],[0,"Res, falda",155],[0,"Res, hígado",135],[0,"Cerdo, lomo",198],[0,"Cerdo, pierna",245],[0,"Cerdo, costilla",277],[0,"Cerdo molido",263],[1,"Tilapia (mojarra)",96],[1,"Huachinango",100],[1,"Atún fresco (aleta amarilla)",109],[1,"Salmón de granja",208],[1,"Camarón",85],[1,"Pulpo",82],[2,"Huevo entero",143],[2,"Leche entera",61],[2,"Leche semidescremada (2 %)",50],[2,"Yogur natural entero",61],[2,"Queso fresco",299],[2,"Queso asadero",356],[2,"Queso chihuahua",374],[2,"Crema ácida",198],[2,"Mantequilla sin sal",717],[3,"Arroz blanco",365],[3,"Arroz integral",367],[3,"Frijol negro",341],[3,"Frijol pinto",347],[3,"Lenteja",352],[3,"Garbanzo",378],[3,"Haba seca",341],[3,"Avena",389],[3,"Pasta seca",371],[3,"Harina de trigo",364],[3,"Maíz blanco en grano",365],[3,"Amaranto",371],[3,"Quinoa",368],[4,"Papa con cáscara",77],[4,"Camote",86],[4,"Zanahoria",41],[4,"Jitomate",18],[4,"Tomate verde (tomatillo)",32],[4,"Cebolla",40],[4,"Ajo",149],[4,"Brócoli",34],[4,"Coliflor",25],[4,"Espinaca",23],[4,"Acelga",19],[4,"Calabacita",17],[4,"Calabaza de Castilla",26],[4,"Chayote",19],[4,"Nopal",16],[4,"Ejote",31],[4,"Chícharo",81],[4,"Elote (grano tierno)",86],[4,"Pepino con cáscara",15],[4,"Lechuga romana",17],[4,"Col (repollo)",25],[4,"Apio",14],[4,"Betabel",43],[4,"Jícama",38],[4,"Champiñón",22],[4,"Chile jalapeño",29],[4,"Chile serrano",32],[4,"Pimiento morrón rojo",26],[4,"Pimiento morrón verde",20],[4,"Cilantro",23],[5,"Aguacate",160],[5,"Plátano",89],[5,"Manzana con cáscara",52],[5,"Pera",57],[5,"Naranja",47],[5,"Mandarina",53],[5,"Toronja",42],[5,"Limón",30],[5,"Mango",60],[5,"Papaya",43],[5,"Piña",50],[5,"Sandía",30],[5,"Melón",34],[5,"Fresa",32],[5,"Uva",69],[5,"Guayaba",68],[5,"Durazno",39],[6,"Tortilla de maíz",218],[6,"Aceite de oliva",884],[6,"Aceite de canola",884],[6,"Azúcar",387],[6,"Miel de abeja",304],[6,"Almendra",579],[6,"Nuez pecana",691],[6,"Nuez de Castilla",654],[6,"Cacahuate",567]]})JSON";
