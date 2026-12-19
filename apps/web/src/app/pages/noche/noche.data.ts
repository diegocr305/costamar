/**
 * Propuesta nocturna de Costa Mar: dos cartas (comida y tragos) para los QR de las mesas.
 * Los datos salen de las cartas finales de Canva. Para cambiar un precio o un plato, edita este archivo y despliega la web.
 *
 * - `precio` es un número en pesos chilenos; en pantalla se muestra sin signo $ (ver NocheComponent).
 * - `foto` es opcional: ruta bajo assets/noche/ (ej. 'ostiones.webp'). Sin foto, la carta se ve igual de completa.
 * - `sugerido` = recomendación editorial de la casa (no es un dato de ventas).
 */
export interface Variante { etiqueta: string; precio: number }
export interface Plato {
  nombre: string;
  desc?: string;
  precio?: number;
  variantes?: Variante[];
  sugerido?: boolean;
  compartir?: boolean;
  picante?: boolean;
  foto?: string;
  combina?: string;
}
export interface Seccion { id: string; titulo: string; lema?: string; nota?: string; items: Plato[] }
export interface CartaNoche {
  tipo: 'comida' | 'tragos';
  eyebrow: string;
  titulo: string;
  acento: string;
  intro: string;
  secciones: Seccion[];
  cruzado: { ruta: string; pregunta: string; boton: string };
}

export const COMIDA: CartaNoche = {
  tipo: 'comida',
  eyebrow: 'Noche Costa Mar',
  titulo: 'Para picar, compartir',
  acento: 'y repetir',
  intro: 'Pide al centro de la mesa y prueba de todo un poco.',
  cruzado: { ruta: '/noche/tragos', pregunta: '¿Ya elegiste con qué brindar?', boton: 'Ver los tragos' },
  secciones: [
    {
      id: 'sugerencias', titulo: 'Sugerencias de la casa', lema: 'Para abrir el apetito',
      items: [
        { nombre: 'Tortitas de choclo', desc: 'Coronadas con palta y rellenas de tartar acevichado.', precio: 14990 },
        { nombre: 'Ostiones a la parmesana', desc: 'Ostiones sazonados y gratinados con el toque especial de la casa.', precio: 14990, sugerido: true },
        { nombre: 'Machas a la parmesana', desc: 'Frescas machas sazonadas y gratinadas con la sazón de siempre.', precio: 13990 },
        { nombre: 'Patacones acevichados', desc: 'Servido como base de nuestro ceviche especial.', precio: 14990 },
        { nombre: 'Choritos a la chalaca', desc: 'Choritos frescos con cebolla, tomate, ají y limón.', precio: 12990 },
      ],
    },
    {
      id: 'chorrillanas', titulo: 'Chorrillanas y papas', lema: 'Sartenazo de sabor',
      items: [
        { nombre: 'La Especial “Costa Mar”', desc: 'Papas rústicas con salteado al wok de filete, pollo, camarón y chorizo artesanal, coronada con 2 huevos fritos.', precio: 18990, sugerido: true, compartir: true },
        { nombre: 'El Saltado Criollo', desc: 'Con una base de papas rústicas, salteado a elección, chorizo artesanal, ají y huevos fritos.', variantes: [{ etiqueta: 'Filete', precio: 17990 }, { etiqueta: 'Mixto', precio: 17990 }, { etiqueta: 'Pollo', precio: 15990 }] },
        { nombre: 'Papas Bravas', desc: 'Una fuente de papas doraditas y crocantes con salsa de rocoto, ají panca y nuestra cremosa huancaína. Una combinación irresistible para picotear y compartir.', precio: 9990, compartir: true },
      ],
    },
    {
      id: 'rondas', titulo: 'Las Rondas', lema: 'Una ronda para toda la mesa',
      items: [
        { nombre: 'La Pretenciosa', desc: 'Camarón al panko, machas a la parmesana, tequeños de champiñón queso, tartar de ceviche y salsa huacamole.', precio: 32990, compartir: true },
        { nombre: 'La Costa Mar', desc: 'Shots de leche de tigre al rocoto, chicharrón de calamar, choritos a la chalaca, tequeños de camarón queso, papas fritas y salsas de la casa.', precio: 29990, compartir: true },
        { nombre: 'La Picotera', desc: 'Ostiones a la parmesana, tequeños de lomo saltado, chicharrón de pescado, alitas acevichadas y salsa tártara.', precio: 29990, compartir: true },
      ],
    },
    {
      id: 'trios', titulo: 'Los Infaltables Tríos', lema: 'Tres sabores, una sola decisión',
      items: [
        { nombre: 'Festival de causas', desc: 'Causa limeña, de pulpo al olivo y causa camarón.', precio: 24990, compartir: true },
        { nombre: 'Trío marino', desc: 'Arroz con mariscos, chicharrón de pescado y ceviche clásico.', precio: 24990, compartir: true },
        { nombre: 'Trilogía de ceviches', desc: '¡Tres ceviches, una pasión! Combinación irresistible de sabores: tradicional, amarillo y picante. Frescura, acidez y carácter peruano en cada bocado.', precio: 24990, compartir: true },
        { nombre: 'Trío costero', desc: 'Chicharrón de pescado, causa limeña y ceviche clásico.', precio: 23990, compartir: true },
        { nombre: 'Trilogía de leche de tigre', desc: 'Disfruta nuestra leche de tigre clásica, de ají amarillo y de rocoto con toda la frescura del mar.', precio: 19990, compartir: true },
      ],
    },
    {
      id: 'tequenos', titulo: 'Tequeños de la casa', lema: 'Crujientes por fuera, jugosos por dentro',
      nota: 'Con huacamole. Todos nuestros rellenos se preparan con una receta tradicional de la casa.',
      items: [
        { nombre: 'Lomo saltado', precio: 10990 },
        { nombre: 'Camarón queso', precio: 10990 },
        { nombre: 'Champiñón queso', precio: 9990 },
        { nombre: 'Solo queso', precio: 9990 },
      ],
    },
    {
      id: 'alitas', titulo: 'Alitas de la casa', lema: 'Elige tu salsa',
      nota: 'Deliciosas alitas de pollo sazonadas y fritas con el auténtico sabor peruano, bañadas en nuestras salsas especiales de la casa, acompañadas de papas fritas.',
      items: [
        { nombre: 'Acevichadas', precio: 14990 },
        { nombre: 'BBQ', precio: 14990 },
        { nombre: 'Infierno', precio: 14990, picante: true },
        { nombre: 'Anticuchera', precio: 14990 },
        { nombre: 'Ronda de alitas', desc: '4 sabores en un solo plato.', precio: 15990, compartir: true, sugerido: true },
      ],
    },
  ],
};

export const TRAGOS: CartaNoche = {
  tipo: 'tragos',
  eyebrow: 'Noche Costa Mar',
  titulo: 'Esta noche',
  acento: 'se brinda',
  intro: 'Tragos de autor y los clásicos que nunca fallan.',
  cruzado: { ruta: '/noche/comida', pregunta: '¿Algo para acompañar el brindis?', boton: 'Ver la comida' },
  secciones: [
    {
      id: 'autor', titulo: 'Tragos de autor', lema: 'Firmados por la casa',
      items: [
        { nombre: 'Peruvian Mule', desc: 'Pisco, maracuyá, triple sec y ginger beer.', precio: 6990, sugerido: true },
        { nombre: 'Mojito de la Buena', desc: 'Ron, jarabe de maracuyá y mix de berries.', precio: 6990 },
        { nombre: 'Berry el Bravo', desc: 'Gin Bombay, mix de berries y Saint Germain, servido con agua tónica.', precio: 6990 },
        { nombre: 'El Viajero', desc: 'Whiskey, aguaymanto, maracuyá y angostura.', precio: 6990 },
        { nombre: 'Enigma Jagger', desc: 'Pisco, jarabe de goma, maracuyá y Jägermeister y ginger ale.', precio: 6990 },
        { nombre: 'Mojito Tropical', desc: 'Bacardí de coco, almíbar de piña y pepino. Una versión refrescante del clásico mojito.', precio: 6990 },
        { nombre: 'La Colorada', desc: 'Gin Beefeater, almíbar de piña, maracuyá y cranberry. Un cóctel vibrante y refrescante.', precio: 6990 },
        { nombre: 'La Fresca', desc: 'Gin Tanqueray, jarabe de maracuyá y tónica, con un toque de limón y jengibre.', precio: 6990 },
        { nombre: 'Orgasmo Múltiple', desc: 'Una experiencia dulce y cremosa con Kahlúa, Amaretto, Baileys y una bola de helado.', precio: 6990 },
        { nombre: 'Negroni Embrujado', desc: 'Beefeater, Campari, Aperol y vermouth rosso. Un cóctel intenso y equilibrado.', precio: 6990, sugerido: true, combina: 'Ostiones a la parmesana' },
        { nombre: 'Sangría de la Casa', desc: 'Una mezcla de vodka, vino tinto, jugo de naranja y triple sec con frutas frescas.', precio: 6990, combina: 'La Costa Mar (ronda)' },
        { nombre: 'El Caribeño', desc: 'Un mix tropical de Bacardí de coco, maracuyá, triple sec y Saint Germain, decorado con albahaca.', precio: 6990 },
      ],
    },
    {
      id: 'infaltables', titulo: 'Los Infaltables', lema: 'Los clásicos que nunca fallan',
      items: [
        { nombre: 'Aperol', desc: 'Aperol con espumante y soda, un aperitivo elegante con presencia y burbujas.', precio: 5990 },
        { nombre: 'Ramazzotti', desc: 'Ramazzotti con espumante y soda, un aperitivo elegante y delicado, con burbujas.', precio: 5990 },
        { nombre: 'Tequila Margarita', desc: 'Tequila, triple sec, lime juice y limón de pica, un cóctel refrescante y vibrante.', precio: 6490 },
        { nombre: 'Mojitos (clásico o sabores)', desc: 'Ron, jarabe de goma, limón y menta.', precio: 6490 },
        { nombre: 'Pisco Sour', desc: 'El clásico coctel peruano con pisco acholado, limón fresco, clara de huevo y dash de amargo de angostura.', precio: 6490, sugerido: true, combina: 'Trío costero' },
        { nombre: 'Chicha Punch', desc: 'Pisco con almíbar de piña, chicha morada y limón, un coctel peruano único.', precio: 6490 },
        { nombre: 'Chilcanos', desc: 'Pisco, ginger ale, limón de pica y un toque de angostura.', precio: 6490, combina: 'Tequeños de la casa' },
        { nombre: 'Piña Colada', desc: 'Infaltable cremoso tropical con ron de coco Bacardí, jugo de piña y crema de coco.', precio: 7990 },
        { nombre: 'Godfather', desc: 'Whiskey Scotch con un toque de Amaretto, suave y con carácter.', precio: 5990 },
        { nombre: 'Pisco Punch', desc: 'Un mix tropical de pisco, almíbar de piña y limón de pica, servido frío.', precio: 6990 },
        { nombre: 'Moscow Mule', desc: 'Refrescante, cítrico con vodka, ginger beer y jugo de limón, servido en una taza de cobre.', precio: 6490 },
      ],
    },
    {
      id: 'vinos-tintos', titulo: 'Vinos tintos', lema: 'Cabernet Sauvignon · Merlot · Carmenere',
      items: [
        { nombre: 'Castillo de Molina Gran Reserva', desc: '750cc', precio: 15990 },
        { nombre: 'Misiones de Rengo', variantes: [{ etiqueta: '750cc', precio: 12990 }, { etiqueta: '375cc', precio: 8990 }, { etiqueta: '187cc', precio: 3990 }] },
      ],
    },
    {
      id: 'vinos-blancos', titulo: 'Vinos blancos', lema: 'Sauvignon Blanc',
      items: [
        { nombre: 'Castillo de Molina Gran Reserva', desc: '750cc', precio: 15990 },
        { nombre: 'Misiones de Rengo', variantes: [{ etiqueta: '750cc', precio: 12990 }, { etiqueta: '375cc', precio: 8990 }, { etiqueta: '187cc', precio: 3990 }] },
        { nombre: 'Chardonnay Reserva Misiones de Rengo', desc: '750cc', precio: 15990 },
      ],
    },
    {
      id: 'bebidas', titulo: 'Bebidas personales', lema: 'Sin alcohol',
      items: [
        { nombre: 'Bebida a elección', desc: 'Consulta por las opciones de variedad y stock.', precio: 2500 },
        { nombre: 'Agua mineral con o sin gas', precio: 2000 },
        { nombre: 'Jugos naturales', desc: 'Variedad de frutas de estación.', precio: 3500 },
      ],
    },
  ],
};

/** Texto del bloque "Ahora" de /mesa y rótulos de las tres cartas. */
export const CARTAS_MESA = [
  { id: 'dia', ruta: '/carta', titulo: 'Carta del día', sub: 'Menú ejecutivo, barcos, ceviches y platos de fondo', desde: 12, hasta: 19 },
  { id: 'comida', ruta: '/noche/comida', titulo: 'Comida de la noche', sub: 'Rondas, tríos, tequeños y chorrillanas', desde: 19, hasta: 24 },
  { id: 'tragos', ruta: '/noche/tragos', titulo: 'Tragos de la noche', sub: 'Tragos de autor y clásicos', desde: 19, hasta: 24 },
] as const;
