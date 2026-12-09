// Sonda de niveles del bus R1/R2 del mando Sanyo RCS-SH80AG.
//
// Lee la tensión del bus con el ADC1 del ESP32-S3, a través de un divisor de
// 100 kΩ y 15 kΩ, y cuenta cuántas lecturas caen en cada tensión. Los picos de
// ese recuento son los niveles del bus: el de reposo (unos 16,7 V) y el que
// aparezca cuando pasan datos. Así se ven sin osciloscopio.
//
// Solo escucha: el pin es una entrada analógica y no transmite nada.
//
// Montaje (primero en la mesa, con la Kiprim haciendo de bus):
//
//   R1 (blanco, +) ──── 100 kΩ ────┬──── GPIO4
//                                  │
//                                15 kΩ
//                                  │
//   R2 (negro, −)  ────────────────┴──── GND del ESP32
//
// Órdenes por el monitor serie (115200 baudios), cada una seguida de Intro:
//   ?         ayuda
//   r         empieza el recuento de cero
//   a         acumular sí/no (sin acumular, cada informe es de los últimos 2 s)
//   h         recuento completo, en tramos de 0,25 V del bus
//   k 16.70   calibra: la tensión real del bus, medida con el polímetro
//   k 0       vuelve al factor nominal del divisor
//   u 13.0    tensión por debajo de la cual una lectura cuenta como «bajada»

#include <Arduino.h>
#include <Preferences.h>

namespace {

// --- Montaje -----------------------------------------------------------------

constexpr uint8_t PIN_BUS = 4;  // GPIO4 = ADC1_CH3. El ADC2 no funciona con WiFi.
constexpr float R_ARRIBA = 100000.0f;  // del bus (R1) al pin
constexpr float R_ABAJO = 15000.0f;    // del pin a GND (R2)
constexpr float FACTOR_NOMINAL = (R_ARRIBA + R_ABAJO) / R_ABAJO;  // 7,667

// --- Recuento ----------------------------------------------------------------

constexpr uint32_t MV_PIN_MAX = 3400;  // a 11 dB el ADC del S3 llega a unos 3,1 V
constexpr uint32_t MV_POR_CAJON = 5;   // 5 mV en el pin son unos 38 mV en el bus
constexpr uint32_t N_CAJONES = MV_PIN_MAX / MV_POR_CAJON + 1;

constexpr uint32_t PERIODO_INFORME_MS = 2000;
constexpr float MINIMO_NIVEL = 0.001f;  // un cajón es de un nivel si tiene ≥ 0,1 % de las lecturas
constexpr float HUECO_ENTRE_NIVELES_V = 0.5f;
constexpr float HISTERESIS_BAJADA_V = 0.3f;
constexpr size_t MAX_NIVELES = 8;

uint32_t cajones[N_CAJONES];
uint32_t total = 0;
uint32_t minMv = UINT32_MAX;
uint32_t maxMv = 0;
uint32_t inicioRecuentoMs = 0;

// Bajadas: cuántas veces cae el bus por debajo del umbral y cuánto duran.
bool abajo = false;
bool armado = false;  // ha visto el bus arriba desde la última pausa
uint32_t tBajadaUs = 0;
uint32_t nBajadas = 0;
uint32_t durMinUs = UINT32_MAX;
uint32_t durMaxUs = 0;
uint64_t durSumaUs = 0;

// Ajustes, guardados en la flash para que sobrevivan a un reinicio.
Preferences prefs;
float factor = FACTOR_NOMINAL;  // tensión del bus = tensión del pin × factor
float umbralBajadaV = 13.0f;
uint32_t umbralBajadaMv = 0;  // el mismo umbral, en mV del pin
uint32_t umbralSubidaMv = 0;
bool acumular = false;

float mvNivelPrincipal = 0;  // media del nivel con más lecturas en el último informe

uint32_t ultimoInformeMs = 0;
char orden[32];
size_t largoOrden = 0;

float aBus(float mvPin) { return mvPin * factor / 1000.0f; }

void recalculaUmbrales() {
  umbralBajadaMv = static_cast<uint32_t>(umbralBajadaV * 1000.0f / factor);
  umbralSubidaMv = static_cast<uint32_t>((umbralBajadaV + HISTERESIS_BAJADA_V) * 1000.0f / factor);
}

void reinicia() {
  memset(cajones, 0, sizeof(cajones));
  total = 0;
  minMv = UINT32_MAX;
  maxMv = 0;
  nBajadas = 0;
  durMinUs = UINT32_MAX;
  durMaxUs = 0;
  durSumaUs = 0;
  abajo = false;
  armado = false;
  inicioRecuentoMs = millis();
}

void muestra() {
  const uint32_t mv = analogReadMilliVolts(PIN_BUS);
  const uint32_t t = micros();

  cajones[min(mv / MV_POR_CAJON, N_CAJONES - 1)]++;
  total++;
  if (mv < minMv) minMv = mv;
  if (mv > maxMv) maxMv = mv;

  if (mv > umbralSubidaMv) armado = true;
  if (!abajo && armado && mv < umbralBajadaMv) {
    abajo = true;
    tBajadaUs = t;
  } else if (abajo && mv > umbralSubidaMv) {
    abajo = false;
    const uint32_t dur = t - tBajadaUs;
    nBajadas++;
    durSumaUs += dur;
    if (dur < durMinUs) durMinUs = dur;
    if (dur > durMaxUs) durMaxUs = dur;
  }
}

void barra(float fraccion) {
  int n = static_cast<int>(fraccion * 40.0f + 0.5f);
  if (n == 0 && fraccion > 0) n = 1;
  for (int i = 0; i < n; i++) Serial.print('#');
}

struct Nivel {
  uint32_t primero, ultimo;  // cajones
  uint64_t lecturas;
  double sumaMv;
};

// Agrupa los cajones con lecturas suficientes en niveles. Dos cajones son del
// mismo nivel si entre ellos hay menos de HUECO_ENTRE_NIVELES_V del bus.
size_t buscaNiveles(Nivel* niveles) {
  const uint32_t minimo = max<uint32_t>(1, static_cast<uint32_t>(total * MINIMO_NIVEL));
  const uint32_t hueco = static_cast<uint32_t>(HUECO_ENTRE_NIVELES_V * 1000.0f / factor / MV_POR_CAJON);
  size_t n = 0;
  for (uint32_t c = 0; c < N_CAJONES; c++) {
    if (cajones[c] < minimo) continue;
    if (n > 0 && c - niveles[n - 1].ultimo <= hueco) {
      niveles[n - 1].ultimo = c;
    } else if (n < MAX_NIVELES) {
      niveles[n++] = {c, c, 0, 0};
    } else {
      break;
    }
  }
  for (size_t i = 0; i < n; i++) {
    for (uint32_t c = niveles[i].primero; c <= niveles[i].ultimo; c++) {
      niveles[i].lecturas += cajones[c];
      niveles[i].sumaMv += static_cast<double>(cajones[c]) * (c * MV_POR_CAJON + MV_POR_CAJON / 2.0);
    }
  }
  return n;
}

void informe() {
  const uint32_t ms = millis() - inicioRecuentoMs;
  if (total == 0 || ms == 0) return;

  Serial.printf("\n-- %.1f s%s · %lu lecturas (%lu por segundo, una cada %lu us) · factor %.3f\n",
                ms / 1000.0f, acumular ? " acumulados" : "", (unsigned long)total,
                (unsigned long)(total * 1000ull / ms), (unsigned long)(ms * 1000ull / total), factor);
  Serial.printf("   Bus de %.2f a %.2f V (en el pin, de %lu a %lu mV)\n", aBus(minMv), aBus(maxMv),
                (unsigned long)minMv, (unsigned long)maxMv);

  Nivel niveles[MAX_NIVELES];
  const size_t n = buscaNiveles(niveles);
  uint64_t enNiveles = 0;
  uint64_t masLecturas = 0;
  Serial.println("   Niveles:");
  for (size_t i = n; i-- > 0;) {  // de la tensión más alta a la más baja
    const Nivel& v = niveles[i];
    const float media = v.sumaMv / v.lecturas;
    const float fraccion = static_cast<float>(v.lecturas) / total;
    enNiveles += v.lecturas;
    if (v.lecturas > masLecturas) {
      masLecturas = v.lecturas;
      mvNivelPrincipal = media;
    }
    Serial.printf("     %6.2f V  (de %5.2f a %5.2f)  %6.2f %%  ", aBus(media),
                  aBus(v.primero * MV_POR_CAJON), aBus((v.ultimo + 1) * MV_POR_CAJON), fraccion * 100.0f);
    barra(fraccion);
    Serial.println();
  }
  Serial.printf("   Entre niveles: %.2f %%\n", 100.0f * (total - enNiveles) / total);

  if (nBajadas > 0) {
    Serial.printf("   Bajadas por debajo de %.1f V: %lu (%.1f por segundo), de %lu a %lu us, media %lu us\n",
                  umbralBajadaV, (unsigned long)nBajadas, nBajadas * 1000.0f / ms, (unsigned long)durMinUs,
                  (unsigned long)durMaxUs, (unsigned long)(durSumaUs / nBajadas));
  } else {
    Serial.printf("   Bajadas por debajo de %.1f V: ninguna\n", umbralBajadaV);
  }
}

void recuentoCompleto() {
  constexpr float TRAMO_V = 0.25f;
  constexpr size_t N_TRAMOS = 120;  // hasta 30 V
  static uint32_t tramos[N_TRAMOS];
  memset(tramos, 0, sizeof(tramos));
  for (uint32_t c = 0; c < N_CAJONES; c++) {
    const size_t t = min<size_t>(aBus(c * MV_POR_CAJON + MV_POR_CAJON / 2.0f) / TRAMO_V, N_TRAMOS - 1);
    tramos[t] += cajones[c];
  }
  Serial.printf("\n-- Recuento completo: %lu lecturas, en tramos de %.2f V del bus\n", (unsigned long)total,
                TRAMO_V);
  if (total == 0) return;
  for (size_t t = N_TRAMOS; t-- > 0;) {
    if (tramos[t] == 0) continue;
    const float fraccion = static_cast<float>(tramos[t]) / total;
    Serial.printf("   %5.2f-%5.2f V  %9lu  %6.2f %%  ", t * TRAMO_V, (t + 1) * TRAMO_V, (unsigned long)tramos[t],
                  fraccion * 100.0f);
    barra(fraccion);
    Serial.println();
  }
}

void ayuda() {
  Serial.println();
  Serial.println("Sonda de niveles del bus R1/R2 (Sanyo RCS-SH80AG). Solo escucha.");
  Serial.printf("Pin GPIO%u · divisor %.0f k / %.0f k · factor %.3f%s · umbral de bajada %.1f V\n", PIN_BUS,
                R_ARRIBA / 1000, R_ABAJO / 1000, factor, factor == FACTOR_NOMINAL ? " (nominal)" : " (calibrado)",
                umbralBajadaV);
  Serial.println("Órdenes: ? ayuda · r de cero · a acumular sí/no · h recuento completo");
  Serial.println("         k 16.70 calibrar con la tensión real · k 0 factor nominal · u 13.0 umbral de bajada");
}

void ejecuta(const char* linea) {
  while (*linea == ' ') linea++;
  const char letra = *linea;
  const char* resto = linea + 1;
  switch (letra) {
    case '?':
      ayuda();
      break;
    case 'r':
      reinicia();
      Serial.println("Recuento de cero.");
      break;
    case 'a':
      acumular = !acumular;
      reinicia();
      Serial.println(acumular ? "Acumulando desde ahora (r para empezar de cero)." : "Informes de 2 s.");
      break;
    case 'h':
      recuentoCompleto();
      break;
    case 'k': {
      const float real = atof(resto);
      if (real <= 0) {
        factor = FACTOR_NOMINAL;
      } else if (mvNivelPrincipal > 0) {
        factor = real * 1000.0f / mvNivelPrincipal;
      } else {
        Serial.println("Aún no hay ningún nivel medido: espera a un informe.");
        break;
      }
      prefs.putFloat("factor", factor);
      recalculaUmbrales();
      reinicia();
      Serial.printf("Factor %.3f (nominal %.3f).\n", factor, FACTOR_NOMINAL);
      break;
    }
    case 'u': {
      const float v = atof(resto);
      if (v <= 0) {
        Serial.println("Escribe la tensión, por ejemplo: u 13.0");
        break;
      }
      umbralBajadaV = v;
      prefs.putFloat("umbral", umbralBajadaV);
      recalculaUmbrales();
      reinicia();
      Serial.printf("Umbral de bajada: %.1f V.\n", umbralBajadaV);
      break;
    }
    case '\0':
      break;
    default:
      Serial.printf("No conozco la orden «%s». ? para la ayuda.\n", linea);
  }
}

void leeOrdenes() {
  while (Serial.available()) {
    const char c = Serial.read();
    if (c == '\n' || c == '\r') {
      orden[largoOrden] = '\0';
      if (largoOrden > 0) ejecuta(orden);
      largoOrden = 0;
    } else if (largoOrden < sizeof(orden) - 1) {
      orden[largoOrden++] = c;
    }
  }
}

}  // namespace

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  analogSetAttenuation(ADC_11db);  // 0 a unos 3,1 V en el pin

  prefs.begin("sonda", false);
  factor = prefs.getFloat("factor", FACTOR_NOMINAL);
  umbralBajadaV = prefs.getFloat("umbral", 13.0f);
  recalculaUmbrales();

  delay(1000);
  ayuda();
  reinicia();
  ultimoInformeMs = millis();
}

void loop() {
  leeOrdenes();
  for (int i = 0; i < 200; i++) muestra();

  const uint32_t ahora = millis();
  if (ahora - ultimoInformeMs >= PERIODO_INFORME_MS) {
    informe();
    ultimoInformeMs = ahora;
    // Mientras se imprime no se mide: una bajada a medias no se cuenta.
    abajo = false;
    armado = false;
    if (!acumular) reinicia();
  }
}
