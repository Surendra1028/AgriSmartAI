import { useState } from 'react';
import { ChevronDown, ChevronUp, Sprout, FlaskConical, Stethoscope } from 'lucide-react';

const SOIL_ICONS = {
  black: '⬛',
  red: '🟥',
  alluvial: '🟫',
  sandy: '🟨',
  clay: '🟤',
  laterite: '⛰️',
  unknown: '🤷',
};

const LAND_ICONS = {
  healthy: '✅',
  dry: '☀️',
  wet: '💧',
  weak: '🥀',
  salty: '🧂',
  recent_fertilizer: '🌿',
};

const SEASON_ICONS = {
  kharif: '🌧️',
  rabi: '❄️',
  summer: '🌞',
};

const WATER_ICONS = {
  rainfed: '🌦️',
  borewell: '⛽',
  canal: '🏞️',
  drip: '💦',
};

const FERT_SYMPTOM_ICONS = {
  yellow_leaves: '🍂',
  purple_weak: '🪻',
  brown_edges: '🔥',
  healthy_green: '💚',
  unsure: '❓',
};

const DISEASE_SYMPTOM_ICONS = {
  leaf_spots: '⚫',
  yellow_curling: '🌀',
  white_powder: '☁️',
  rotting_fruit: '🍎',
  insect_damage: '🐛',
  dry_wilting: '🥀',
};

export const DEFAULT_FARMER_OPTIONS = {
  crops: [
    { value: 'rice', en: 'Rice (Paddy)', te: 'వరి' },
    { value: 'maize', en: 'Maize (Corn)', te: 'మొక్కజొన్న' },
    { value: 'cotton', en: 'Cotton', te: 'పత్తి' },
    { value: 'chickpea', en: 'Chickpea (Bengal Gram)', te: 'శనగలు' },
    { value: 'blackgram', en: 'Black Gram (Urad)', te: 'మినుములు' },
    { value: 'mungbean', en: 'Green Gram (Moong)', te: 'పెసలు' },
    { value: 'pigeonpeas', en: 'Pigeon Pea (Red Gram)', te: 'కందులు' },
    { value: 'banana', en: 'Banana', te: 'అరటి' },
    { value: 'mango', en: 'Mango', te: 'మామిడి' },
    { value: 'coconut', en: 'Coconut', te: 'కొబ్బరి' },
    { value: 'papaya', en: 'Papaya', te: 'బొప్పాయి' },
    { value: 'pomegranate', en: 'Pomegranate', te: 'దానిమ్మ' },
    { value: 'watermelon', en: 'Watermelon', te: 'పుచ్చకాయ' },
    { value: 'muskmelon', en: 'Muskmelon', te: 'కర్బూజా' },
    { value: 'grapes', en: 'Grapes', te: 'ద్రాక్ష' },
    { value: 'apple', en: 'Apple', te: 'ఆపిల్' },
    { value: 'orange', en: 'Orange', te: 'నారింజ' },
    { value: 'coffee', en: 'Coffee', te: 'కాఫీ' },
    { value: 'jute', en: 'Jute', te: 'జనపనార' },
    { value: 'kidneybeans', en: 'Kidney Beans (Rajma)', te: 'రాజ్మా' },
    { value: 'lentil', en: 'Lentil (Masoor)', te: 'మసూర్ పప్పు' },
    { value: 'mothbeans', en: 'Moth Beans', te: 'మోత్ గింజలు' },
  ],
  soil_types: [
    { value: 'black', en: 'Black Soil (Regur)', te: 'నల్లరేగడి నేల', desc_en: 'Dark, sticky soil that holds water well', desc_te: 'తేమను బాగా నిలుపుకునే నల్లటి మట్టి' },
    { value: 'red', en: 'Red Soil', te: 'ఎర్ర నేల', desc_en: 'Reddish, loose soil that drains quickly', desc_te: 'నీరు త్వరగా ఇంకిపోయే ఎర్రటి మట్టి' },
    { value: 'alluvial', en: 'River / Alluvial Soil', te: 'ఒండ్రు నేల', desc_en: 'Soft, fertile soil near rivers and canals', desc_te: 'నదులు, కాలువల దగ్గర సారవంతమైన మట్టి' },
    { value: 'sandy', en: 'Sandy Soil', te: 'ఇసుక నేల', desc_en: 'Light, grainy soil that dries out fast', desc_te: 'తేలికగా, త్వరగా ఎండిపోయే ఇసుక మట్టి' },
    { value: 'clay', en: 'Clay / Loamy Soil', te: 'బంకమట్టి / గర్ప నేల', desc_en: 'Smooth, heavy soil good for holding moisture', desc_te: 'తేమను ఎక్కువసేపు నిలుపుకునే బరువైన మట్టి' },
    { value: 'laterite', en: 'Hill / Laterite Soil', te: 'కొండ / లాటరైట్ నేల', desc_en: 'Stony reddish-brown soil in hilly or rainy areas', desc_te: 'వర్షాలు ఎక్కువ పడే కొండ ప్రాంతాల మట్టి' },
    { value: 'unknown', en: 'Not sure / Mixed Soil', te: 'తెలియదు / మిశ్రమ నేల', desc_en: 'Use a safe average if you are unsure', desc_te: 'ఖచ్చితంగా తెలియకపోతే దీన్ని ఎంచుకోండి' },
  ],
  land_conditions: [
    { value: 'healthy', en: 'Healthy & Fertile', te: 'మంచి సారవంతమైన భూమి', desc_en: 'Good crop yield in past seasons', desc_te: 'గత పంటలలో మంచి దిగుబడి వచ్చింది' },
    { value: 'dry', en: 'Dry / Cracked', te: 'పొడిగా / పగుళ్లు ఉన్న భూమి', desc_en: 'Low moisture, cracks in summer', desc_te: 'నీటి తేమ తక్కువగా ఉంటుంది' },
    { value: 'wet', en: 'Very Wet / Waterlogged', te: 'తేమ ఎక్కువ / నీరు నిలిచే భూమి', desc_en: 'Water stays on field after rain', desc_te: 'వర్షం పడిన తర్వాత నీరు నిలుస్తుంది' },
    { value: 'weak', en: 'Weak / Low Yield', te: 'బలహీన నేల / దిగుబడి తక్కువ', desc_en: 'Plants grow slowly even with watering', desc_te: 'నీరు పెట్టినా పైరు సరిగ్గా పెరగడం లేదు' },
    { value: 'salty', en: 'Salty / White Crust', te: 'చౌడు / ఉప్పు కనిపించే భూమి', desc_en: 'White salty patches on dry soil', desc_te: 'నేలపై తెల్లటి ఉప్పు మచ్చలు ఉంటాయి' },
    { value: 'recent_fertilizer', en: 'Recently Fertilized', te: 'ఇటీవలే ఎరువు వేసిన భూమి', desc_en: 'Added manure or fertilizer in last 2–3 weeks', desc_te: 'గత 2–3 వారాలలో ఎరువు లేదా కంపోస్ట్ వేశారు' },
  ],
  seasons: [
    { value: 'kharif', en: 'Rainy Season (Kharif)', te: 'వర్షాకాలం (ఖరీఫ్)', months_en: 'June – October', months_te: 'జూన్ – అక్టోబర్' },
    { value: 'rabi', en: 'Winter Season (Rabi)', te: 'శీతాకాలం (రబీ)', months_en: 'November – March', months_te: 'నవంబర్ – మార్చి' },
    { value: 'summer', en: 'Summer Season (Zaid)', te: 'వేసవి కాలం (జైద్)', months_en: 'March – June', months_te: 'మార్చి – జూన్' },
  ],
  irrigation_options: [
    { value: 'rainfed', en: 'Rain only', te: 'వర్షాధారం మాత్రమే', desc_en: 'Depends mainly on rainfall', desc_te: 'ఎక్కువగా వర్షంపైనే ఆధారపడుతుంది' },
    { value: 'borewell', en: 'Borewell / Well', te: 'బోర్ / బావి నీరు', desc_en: 'Water available when needed', desc_te: 'అవసరమైనప్పుడు నీరు అందుబాటులో ఉంటుంది' },
    { value: 'canal', en: 'Canal / River / Tank', te: 'కాలువ / నది / చెరువు', desc_en: 'Steady, abundant water supply', desc_te: 'నిరంతర, సమృద్ధిగా నీటి వసతి' },
    { value: 'drip', en: 'Drip / Sprinkler', te: 'డ్రిప్ / తుంపర్ల నీరు', desc_en: 'Controlled water-saving irrigation', desc_te: 'తక్కువ నీటితో సమర్థవంతమైన సాగు' },
  ],
  climate_zones: [
    { value: 'auto', en: 'Detect from location', te: 'ప్రాంతం ఆధారంగా గుర్తించు' },
    { value: 'coastal', en: 'Coastal / Humid (e.g. Nellore, Vizag, Krishna)', te: 'తీర ప్రాంతం / తేమ ఎక్కువ (ఉదా: నెల్లూరు, వైజాగ్, కృష్ణా)' },
    { value: 'dry_plains', en: 'Dry Plains (e.g. Anantapur, Kurnool, Telangana)', te: 'మెట్ట / పొడి ప్రాంతం (ఉదా: అనంతపురం, కర్నూలు, తెలంగాణ)' },
    { value: 'north_plains', en: 'Northern Plains (e.g. Punjab, UP, Bihar, MP)', te: 'ఉత్తర మైదానాలు (ఉదా: పంజాబ్, యూపీ, బీహార్, ఎంపీ)' },
    { value: 'high_rain', en: 'High Rainfall (e.g. Kerala, Konkan, Assam)', te: 'అధిక వర్షపాతం (ఉదా: కేరళ, కొంకణ్, అసోం)' },
    { value: 'hills', en: 'Cool / Hilly Area (e.g. Araku, Ooty, Himachal)', te: 'చల్లని / కొండ ప్రాంతం (ఉదా: అరకు, ఊటీ, హిమాచల్)' },
  ],
  fertilizer_symptoms: [
    { value: 'yellow_leaves', en: 'Yellow or pale leaves', te: 'ఆకులు పసుపు / లేత ఆకుపచ్చ రంగు', desc_en: 'Lower leaves turn yellow; plant looks weak', desc_te: 'కింది ఆకులు పసుపుగా మారి పైరు బలహీనంగా ఉంది' },
    { value: 'purple_weak', en: 'Purple edges / slow growth', te: 'ఊదా రంగు అంచులు / పెరుగుదల తక్కువ', desc_en: 'Stems look thin, roots weak, slow flowering', desc_te: 'కాండం సన్నగా, పూత ఆలస్యంగా వస్తోంది' },
    { value: 'brown_edges', en: 'Dry brown leaf edges / small fruit', te: 'ఆకు అంచులు ఎండినవి / చిన్న కాయలు', desc_en: 'Tips look burnt/brown; grains or fruits stay small', desc_te: 'ఆకు చివర్లు మాడినట్లు కనిపిస్తాయి, కాయలు చిన్నగా ఉంటాయి' },
    { value: 'healthy_green', en: 'Leaves look green & healthy', te: 'ఆకులు పచ్చగా, ఆరోగ్యంగా ఉన్నాయి', desc_en: 'No major yellowing, spots, or drying', desc_te: 'పెద్దగా పసుపు లేదా ఎండడం కనిపించడం లేదు' },
    { value: 'unsure', en: 'Not sure (General check)', te: 'తెలియదు (సాధారణ సలహా)', desc_en: 'Give me a safe starting plan for this crop', desc_te: 'ఈ పంటకు సురక్షితమైన ఎరువుల ప్రణాళిక ఇవ్వండి' },
  ],
  disease_symptoms: [
    { value: 'leaf_spots', en: 'Spots or marks on leaves', te: 'ఆకులపై మచ్చలు / చుక్కలు' },
    { value: 'yellow_curling', en: 'Yellowing or curling leaves', te: 'ఆకులు పసుపుపారి ముడుచుకోవడం' },
    { value: 'white_powder', en: 'White powder or mold', te: 'ఆకులపై తెల్లని పొడి / బూజు' },
    { value: 'rotting_fruit', en: 'Dark, soft, or rotting fruit', te: 'పండ్లు నల్లబడటం / కుళ్లిపోవడం' },
    { value: 'insect_damage', en: 'Holes, bites, or tiny webs', te: 'ఆకులకు రంధ్రాలు / పురుగుల నష్టం' },
    { value: 'dry_wilting', en: 'Wilting or drying plants', te: 'మొక్కలు వాడిపోవడం / ఎండిపోవడం' },
  ],
};

function label(item, language) {
  return language === 'te' ? item.te : item.en;
}

function subLabel(item, language, enKey = 'desc_en', teKey = 'desc_te') {
  return language === 'te' ? item[teKey] : item[enKey];
}

function txt(en, te, language) {
  return language === 'te' ? te : en;
}

function ToggleCard({ active, onClick, icon, title, subtitle }) {
  return (
    <button
      type="button"
      onClick={onClick}
      className={
        'flex flex-col items-start rounded-2xl border-2 p-3.5 text-left transition-all ' +
        (active
          ? 'border-emerald-600 bg-emerald-50 shadow-sm ring-1 ring-emerald-500/30'
          : 'border-slate-200 bg-white hover:border-emerald-300 hover:bg-emerald-50/30')
      }
    >
      <div className="flex w-full items-center gap-2">
        <span className="text-xl" aria-hidden="true">{icon}</span>
        <span className="text-sm font-bold text-slate-900">{title}</span>
      </div>
      {subtitle && <span className="mt-1 text-xs text-slate-600 leading-snug">{subtitle}</span>}
    </button>
  );
}

export function ModeSwitch({ mode, setMode, language }) {
  return (
    <div className="mb-5 grid grid-cols-1 gap-2 rounded-2xl bg-emerald-50 p-1.5 sm:grid-cols-2 border border-emerald-100">
      <button
        type="button"
        onClick={() => setMode('easy')}
        className={
          'rounded-xl px-4 py-2.5 text-sm font-bold transition-all ' +
          (mode === 'easy'
            ? 'bg-emerald-700 text-white shadow-sm'
            : 'text-emerald-900 hover:bg-white/70')
        }
      >
        🌾 {txt('Easy Mode (No Soil Report Needed)', 'సులభ విధానం (రిపోర్ట్ అవసరం లేదు)', language)}
      </button>
      <button
        type="button"
        onClick={() => setMode('lab')}
        className={
          'rounded-xl px-4 py-2.5 text-sm font-bold transition-all ' +
          (mode === 'lab'
            ? 'bg-slate-800 text-white shadow-sm'
            : 'text-slate-700 hover:bg-white/70')
        }
      >
        🧪 {txt('Soil Report Mode (NPK Values)', 'మట్టి రిపోర్ట్ విధానం (NPK విలువలు)', language)}
      </button>
    </div>
  );
}

export function FarmerCropForm({ options, language, busy, onSubmit }) {
  const [form, setForm] = useState({
    location: '',
    climate_zone: 'auto',
    season: 'kharif',
    soil_type: 'black',
    irrigation: 'borewell',
    land_condition: 'healthy',
  });

  const locationPresets = [
    { value: 'Nellore', en: 'Nellore', te: 'నెల్లూరు' },
    { value: 'Guntur', en: 'Guntur', te: 'గుంటూరు' },
    { value: 'Vijayawada', en: 'Vijayawada', te: 'విజయవాడ' },
    { value: 'Anantapur', en: 'Anantapur', te: 'అనంతపురం' },
    { value: 'Warangal', en: 'Warangal', te: 'వరంగల్' },
    { value: 'Hyderabad', en: 'Hyderabad', te: 'హైదరాబాద్' },
    { value: 'Visakhapatnam', en: 'Vizag', te: 'వైజాగ్' },
  ];

  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-emerald-100 bg-emerald-50/70 p-4 text-sm text-emerald-950">
        <b>{txt('No soil report? No problem!', 'మట్టి రిపోర్ట్ లేదా? ఫర్వాలేదు!', language)}</b>{' '}
        {txt(
          'Just tap your soil type, season, water source, and land condition. Our trained AI model will suggest the best crops for you.',
          'మీ మట్టి రకం, కాలం, నీటి వసతి మరియు భూమి పరిస్థితిని ఎంచుకోండి. మా AI మోడల్ మీకు సరైన పంటలను సూచిస్తుంది.',
          language
        )}
      </div>

      {/* 1. Location */}
      <div>
        <h3 className="mb-2 text-base font-bold text-slate-900">
          1. 📍 {txt('Your village, district, or area', 'మీ గ్రామం, జిల్లా లేదా ప్రాంతం', language)}
        </h3>
        <div className="grid gap-3 md:grid-cols-2">
          <input
            type="text"
            maxLength={120}
            className="w-full rounded-xl border border-slate-300 bg-white p-3.5 text-sm font-medium focus:border-emerald-600 focus:outline-none"
            placeholder={txt('Example: Nellore, Guntur, Warangal', 'ఉదా: నెల్లూరు, గుంటూరు, వరంగల్', language)}
            value={form.location}
            onChange={(e) => setForm({ ...form, location: e.target.value })}
          />
          <select
            className="w-full rounded-xl border border-slate-300 bg-white p-3.5 text-sm font-medium focus:border-emerald-600 focus:outline-none"
            value={form.climate_zone}
            onChange={(e) => setForm({ ...form, climate_zone: e.target.value })}
          >
            {options.climate_zones.map((z) => (
              <option key={z.value} value={z.value}>
                {label(z, language)}
              </option>
            ))}
          </select>
        </div>
        <div className="mt-2 flex flex-wrap gap-1.5">
          {locationPresets.map((p) => (
            <button
              key={p.value}
              type="button"
              onClick={() => setForm({ ...form, location: p.value, climate_zone: 'auto' })}
              className="rounded-full border border-emerald-200 bg-white px-3 py-1 text-xs font-semibold text-emerald-800 hover:bg-emerald-50"
            >
              {language === 'te' ? p.te : p.en}
            </button>
          ))}
        </div>
      </div>

      {/* 2. Season */}
      <div>
        <h3 className="mb-2 text-base font-bold text-slate-900">
          2. 🌦️ {txt('Which season are you planting?', 'ఏ కాలంలో పంట వేస్తున్నారు?', language)}
        </h3>
        <div className="grid gap-2.5 sm:grid-cols-3">
          {options.seasons.map((s) => (
            <ToggleCard
              key={s.value}
              active={form.season === s.value}
              onClick={() => setForm({ ...form, season: s.value })}
              icon={SEASON_ICONS[s.value] || '🌤️'}
              title={label(s, language)}
              subtitle={subLabel(s, language, 'months_en', 'months_te')}
            />
          ))}
        </div>
      </div>

      {/* 3. Soil type */}
      <div>
        <h3 className="mb-2 text-base font-bold text-slate-900">
          3. 🪴 {txt('What type of soil is in your field?', 'మీ పొలంలో ఎలాంటి మట్టి ఉంది?', language)}
        </h3>
        <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
          {options.soil_types.map((s) => (
            <ToggleCard
              key={s.value}
              active={form.soil_type === s.value}
              onClick={() => setForm({ ...form, soil_type: s.value })}
              icon={SOIL_ICONS[s.value] || '🌱'}
              title={label(s, language)}
              subtitle={subLabel(s, language)}
            />
          ))}
        </div>
      </div>

      {/* 4. Water source */}
      <div>
        <h3 className="mb-2 text-base font-bold text-slate-900">
          4. 💧 {txt('How do you water your crop?', 'మీ పొలానికి నీటి వసతి ఏమిటి?', language)}
        </h3>
        <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-4">
          {options.irrigation_options.map((w) => (
            <ToggleCard
              key={w.value}
              active={form.irrigation === w.value}
              onClick={() => setForm({ ...form, irrigation: w.value })}
              icon={WATER_ICONS[w.value] || '💧'}
              title={label(w, language)}
              subtitle={subLabel(w, language)}
            />
          ))}
        </div>
      </div>

      {/* 5. Land condition */}
      <div>
        <h3 className="mb-2 text-base font-bold text-slate-900">
          5. 🌾 {txt('How is your land condition?', 'మీ భూమి పరిస్థితి ఎలా ఉంది?', language)}
        </h3>
        <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
          {options.land_conditions.map((c) => (
            <ToggleCard
              key={c.value}
              active={form.land_condition === c.value}
              onClick={() => setForm({ ...form, land_condition: c.value })}
              icon={LAND_ICONS[c.value] || '🌾'}
              title={label(c, language)}
              subtitle={subLabel(c, language)}
            />
          ))}
        </div>
      </div>

      <button
        type="button"
        disabled={busy}
        onClick={() => onSubmit(form)}
        className="flex w-full items-center justify-center gap-2 rounded-2xl bg-emerald-700 px-6 py-4 text-base font-bold text-white shadow-sm hover:bg-emerald-800 disabled:opacity-60 sm:w-auto"
      >
        <Sprout size={20} />
        {busy
          ? txt('Finding best crop…', 'ఉత్తమ పంటను వెతుకుతోంది…', language)
          : txt('Suggest Best Crops for Me', 'నా పొలానికి ఉత్తమ పంటలు చూపించు', language)}
      </button>
    </div>
  );
}

export function FarmerFertilizerForm({ options, language, busy, onSubmit }) {
  const [form, setForm] = useState({
    crop: 'rice',
    land_acres: 1,
    soil_type: 'black',
    land_condition: 'healthy',
    season: 'kharif',
    location: '',
    symptoms: ['unsure'],
  });

  function toggleSymptom(val) {
    setForm((prev) => {
      if (val === 'healthy_green' || val === 'unsure') {
        return { ...prev, symptoms: [val] };
      }
      const cleaned = prev.symptoms.filter((s) => s !== 'healthy_green' && s !== 'unsure');
      const exists = cleaned.includes(val);
      const next = exists ? cleaned.filter((s) => s !== val) : [...cleaned, val];
      return { ...prev, symptoms: next.length ? next : ['unsure'] };
    });
  }

  return (
    <div className="space-y-6">
      <div className="rounded-2xl border border-emerald-100 bg-emerald-50/70 p-4 text-sm text-emerald-950">
        <b>{txt('Easy Fertilizer Plan — No NPK numbers needed!', 'సులభ ఎరువుల ప్రణాళిక — NPK విలువలు అవసరం లేదు!', language)}</b>{' '}
        {txt(
          'Tell us your crop, field size (in acres), soil type, and how the leaves look. We will show how many bags of Urea, DAP, and Potash you need.',
          'మీ పంట, పొలం విస్తీర్ణం (ఎకరాల్లో), మట్టి రకం మరియు ఆకులు ఎలా ఉన్నాయో చెప్పండి. ఎంత యూరియా, DAP, పొటాష్ అవసరమో సులభంగా చూపిస్తాము.',
          language
        )}
      </div>

      {/* 1. Crop & Field Size */}
      <div className="grid gap-4 md:grid-cols-2">
        <div>
          <label className="mb-2 block text-base font-bold text-slate-900">
            1. 🌱 {txt('Which crop are you growing?', 'మీరు ఏ పంట వేస్తున్నారు?', language)}
          </label>
          <select
            className="w-full rounded-xl border border-slate-300 bg-white p-3.5 text-sm font-semibold focus:border-emerald-600 focus:outline-none"
            value={form.crop}
            onChange={(e) => setForm({ ...form, crop: e.target.value })}
          >
            {options.crops.map((c) => (
              <option key={c.value} value={c.value}>
                {language === 'te' ? `${c.te} (${c.en})` : `${c.en} — ${c.te}`}
              </option>
            ))}
          </select>
        </div>

        <div>
          <label className="mb-2 block text-base font-bold text-slate-900">
            2. 📏 {txt('How big is your field? (Acres)', 'మీ పొలం ఎంత? (ఎకరాలలో)', language)}
          </label>
          <div className="flex items-center gap-2">
            <input
              type="number"
              min={0.1}
              max={1000}
              step="any"
              className="w-28 rounded-xl border border-slate-300 bg-white p-3.5 text-sm font-bold focus:border-emerald-600 focus:outline-none"
              value={form.land_acres}
              onChange={(e) =>
                setForm({ ...form, land_acres: e.target.value === '' ? '' : Number(e.target.value) })
              }
            />
            {[0.5, 1, 2, 5].map((a) => (
              <button
                key={a}
                type="button"
                onClick={() => setForm({ ...form, land_acres: a })}
                className={
                  'rounded-xl border px-3 py-2.5 text-xs font-bold ' +
                  (form.land_acres === a
                    ? 'border-emerald-600 bg-emerald-700 text-white'
                    : 'border-slate-200 bg-white text-slate-700 hover:border-emerald-400')
                }
              >
                {a} {txt('ac', 'ఎక', language)}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* 3. Soil type */}
      <div>
        <h3 className="mb-2 text-base font-bold text-slate-900">
          3. 🪴 {txt('Your soil type', 'మీ మట్టి రకం', language)}
        </h3>
        <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
          {options.soil_types.map((s) => (
            <ToggleCard
              key={s.value}
              active={form.soil_type === s.value}
              onClick={() => setForm({ ...form, soil_type: s.value })}
              icon={SOIL_ICONS[s.value] || '🌱'}
              title={label(s, language)}
              subtitle={subLabel(s, language)}
            />
          ))}
        </div>
      </div>

      {/* 4. Land condition */}
      <div>
        <h3 className="mb-2 text-base font-bold text-slate-900">
          4. 🌾 {txt('Land condition', 'భూమి పరిస్థితి', language)}
        </h3>
        <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
          {options.land_conditions.map((c) => (
            <ToggleCard
              key={c.value}
              active={form.land_condition === c.value}
              onClick={() => setForm({ ...form, land_condition: c.value })}
              icon={LAND_ICONS[c.value] || '🌾'}
              title={label(c, language)}
              subtitle={subLabel(c, language)}
            />
          ))}
        </div>
      </div>

      {/* 5. Visible plant symptoms */}
      <div>
        <h3 className="mb-1 text-base font-bold text-slate-900">
          5. 👀 {txt('How do your plants look right now? (Tap all that match)', 'మీ మొక్కలు ఇప్పుడు ఎలా కనిపిస్తున్నాయి? (సరిపోయేవన్నీ ఎంచుకోండి)', language)}
        </h3>
        <p className="mb-2.5 text-xs text-slate-500">
          {txt('Simple leaf signs help estimate what food your crop needs.', 'ఆకుల రంగు, పెరుగుదల ఆధారంగా పంటకు కావలసిన ఎరువులను అంచనా వేస్తాము.', language)}
        </p>
        <div className="grid gap-2.5 sm:grid-cols-2 lg:grid-cols-3">
          {options.fertilizer_symptoms.map((s) => (
            <ToggleCard
              key={s.value}
              active={form.symptoms.includes(s.value)}
              onClick={() => toggleSymptom(s.value)}
              icon={FERT_SYMPTOM_ICONS[s.value] || '🍃'}
              title={label(s, language)}
              subtitle={subLabel(s, language)}
            />
          ))}
        </div>
      </div>

      {/* Optional Location & Season */}
      <div className="grid gap-3 sm:grid-cols-2">
        <input
          type="text"
          maxLength={120}
          className="w-full rounded-xl border border-slate-200 bg-white p-3 text-sm"
          placeholder={txt('Optional: Village / district (e.g. Guntur)', 'ఐచ్ఛికం: గ్రామం / జిల్లా (ఉదా: గుంటూరు)', language)}
          value={form.location}
          onChange={(e) => setForm({ ...form, location: e.target.value })}
        />
        <select
          className="w-full rounded-xl border border-slate-200 bg-white p-3 text-sm"
          value={form.season}
          onChange={(e) => setForm({ ...form, season: e.target.value })}
        >
          {options.seasons.map((s) => (
            <option key={s.value} value={s.value}>
              {label(s, language)}
            </option>
          ))}
        </select>
      </div>

      <button
        type="button"
        disabled={busy || !form.land_acres || form.land_acres < 0.1}
        onClick={() => onSubmit({ ...form, land_acres: Number(form.land_acres) || 1 })}
        className="flex w-full items-center justify-center gap-2 rounded-2xl bg-emerald-700 px-6 py-4 text-base font-bold text-white shadow-sm hover:bg-emerald-800 disabled:opacity-60 sm:w-auto"
      >
        <FlaskConical size={20} />
        {busy
          ? txt('Preparing simple plan…', 'ఎరువుల ప్రణాళిక సిద్ధమవుతోంది…', language)
          : txt('Show My Simple Fertilizer Plan', 'నా సులభ ఎరువుల ప్రణాళిక చూపించు', language)}
      </button>
    </div>
  );
}

export function SymptomCheckerCard({ options, language, busy, onSubmit }) {
  const [crop, setCrop] = useState('');
  const [symptoms, setSymptoms] = useState([]);

  function toggle(val) {
    setSymptoms((prev) =>
      prev.includes(val) ? prev.filter((x) => x !== val) : [...prev, val]
    );
  }

  return (
    <div className="mt-6 rounded-2xl border border-sky-200 bg-sky-50/50 p-5">
      <div className="flex items-center gap-2">
        <Stethoscope className="text-sky-700" size={22} />
        <h3 className="text-lg font-bold text-slate-900">
          {txt('No photo right now? Quick Symptom Check', 'ఫోటో లేదా? లక్షణాలతో త్వరగా తెలుసుకోండి', language)}
        </h3>
      </div>
      <p className="mt-1 text-xs text-slate-600">
        {txt(
          'Pick your crop and what you see on the plant for simple first-step advice in English & Telugu.',
          'మీ పంటను మరియు మొక్కపై కనిపించే సమస్యలను ఎంచుకుంటే, వెంటనే చేయవలసిన సులభమైన సూచనలు ఇస్తాము.',
          language
        )}
      </p>

      <div className="mt-4 max-w-sm">
        <label className="mb-1 block text-xs font-bold text-slate-700">
          {txt('Crop name (optional)', 'పంట పేరు (ఐచ్ఛికం)', language)}
        </label>
        <select
          className="w-full rounded-xl border border-slate-300 bg-white p-2.5 text-sm"
          value={crop}
          onChange={(e) => setCrop(e.target.value)}
        >
          <option value="">{txt('Any crop / Not sure', 'ఏదైనా పంట / తెలియదు', language)}</option>
          {options.crops.map((c) => (
            <option key={c.value} value={c.value}>
              {language === 'te' ? `${c.te} (${c.en})` : `${c.en} — ${c.te}`}
            </option>
          ))}
        </select>
      </div>

      <div className="mt-4 grid gap-2 sm:grid-cols-2 lg:grid-cols-3">
        {options.disease_symptoms.map((s) => (
          <ToggleCard
            key={s.value}
            active={symptoms.includes(s.value)}
            onClick={() => toggle(s.value)}
            icon={DISEASE_SYMPTOM_ICONS[s.value] || '🍃'}
            title={label(s, language)}
          />
        ))}
      </div>

      <button
        type="button"
        disabled={busy || symptoms.length === 0}
        onClick={() => onSubmit({ crop, symptoms })}
        className="mt-4 rounded-xl bg-sky-700 px-5 py-3 text-sm font-bold text-white hover:bg-sky-800 disabled:opacity-50"
      >
        {busy
          ? txt('Checking…', 'పరిశీలిస్తోంది…', language)
          : txt('Get Simple Advice for These Signs', 'ఈ లక్షణాలకు సులభ సలహా పొందండి', language)}
      </button>
    </div>
  );
}

export function FarmerCropResult({ result, language }) {
  const [showTech, setShowTech] = useState(false);
  const lang = language === 'te' ? 'te' : 'en';
  const sum = result.friendly_summary?.[lang] || result.friendly_summary?.en;
  const est = result.estimated_inputs;

  return (
    <div className="mt-4 space-y-4">
      <div className="rounded-2xl border border-emerald-200 bg-gradient-to-br from-emerald-50 to-green-50 p-5 text-emerald-950">
        <p className="text-xs font-bold uppercase tracking-wider text-emerald-700">
          {txt('AI Crop Suggestion (No Soil Report Needed)', 'AI పంట సూచన (మట్టి రిపోర్ట్ అవసరం లేదు)', language)}
        </p>
        <h3 className="mt-1 text-2xl font-black sm:text-3xl">{sum?.headline}</h3>
        <p className="mt-1 text-sm font-semibold text-emerald-800">
          {result.prediction_name?.en} · {result.prediction_name?.te}
        </p>
        <p className="mt-3 text-sm leading-relaxed text-slate-800">{sum?.why_it_fits}</p>
      </div>

      {Array.isArray(result.top_options) && result.top_options.length > 0 && (
        <div>
          <h4 className="mb-2 text-sm font-bold text-slate-800">
            {txt('Top 3 Matching Crops for Your Field', 'మీ పొలానికి సరిపోయే 3 ఉత్తమ పంటలు', language)}
          </h4>
          <div className="grid gap-3 sm:grid-cols-3">
            {result.top_options.map((opt, idx) => (
              <div
                key={opt.crop}
                className={
                  'rounded-xl border p-4 ' +
                  (idx === 0
                    ? 'border-emerald-400 bg-emerald-50/70'
                    : 'border-slate-200 bg-white')
                }
              >
                <p className="text-xs font-bold text-emerald-700">
                  #{idx + 1} {idx === 0 ? txt('Best Match', 'ఉత్తమ ఎంపిక', language) : txt('Good Option', 'మరో మంచి ఎంపిక', language)}
                </p>
                <p className="mt-1 text-lg font-extrabold text-slate-900">
                  {lang === 'te' ? opt.name_te : opt.name_en}
                </p>
                <p className="text-xs text-slate-600">
                  {lang === 'te' ? opt.name_en : opt.name_te}
                </p>
                <p className="mt-2 inline-block rounded-full bg-white px-2.5 py-0.5 text-xs font-bold text-emerald-800 border border-emerald-200">
                  {txt('Match', 'సరిపోలిక', language)}: {opt.match_percent}%
                </p>
              </div>
            ))}
          </div>
        </div>
      )}

      {sum?.practical_tips && (
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <h4 className="mb-2 text-sm font-bold text-slate-900">
            ✅ {txt('Practical Next Steps', 'తదుపరి సులభమైన చర్యలు', language)}
          </h4>
          <ul className="space-y-1.5 text-sm text-slate-700">
            {sum.practical_tips.map((tip, i) => (
              <li key={i} className="flex gap-2">
                <span className="font-bold text-emerald-700">•</span>
                <span>{tip}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      <p className="rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs leading-relaxed text-amber-950">
        {sum?.disclaimer}
      </p>

      {est && (
        <div className="rounded-xl border border-slate-200 bg-slate-50">
          <button
            type="button"
            onClick={() => setShowTech((v) => !v)}
            className="flex w-full items-center justify-between px-4 py-2.5 text-xs font-semibold text-slate-700"
          >
            <span>
              {txt(
                'Show estimated soil & weather numbers sent to AI model',
                'AI మోడల్‌కు పంపిన అంచనా మట్టి మరియు వాతావరణ విలువలు చూడండి',
                language
              )}
            </span>
            {showTech ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
          </button>
          {showTech && (
            <div className="grid grid-cols-2 gap-2 border-t border-slate-200 p-3 text-xs text-slate-700 sm:grid-cols-4">
              <div><b>N:</b> {est.N}</div>
              <div><b>P:</b> {est.P}</div>
              <div><b>K:</b> {est.K}</div>
              <div><b>pH:</b> {est.ph}</div>
              <div><b>Temp:</b> {est.temperature}°C</div>
              <div><b>Humidity:</b> {est.humidity}%</div>
              <div><b>Rainfall:</b> {est.rainfall} mm</div>
              <div><b>Model:</b> {result.model_used}</div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export function FarmerFertilizerResult({ result, language }) {
  const [showTech, setShowTech] = useState(false);
  const lang = language === 'te' ? 'te' : 'en';
  const sum = result.friendly_summary?.[lang] || result.friendly_summary?.en;
  const est = result.estimated_inputs;

  return (
    <div className="mt-4 space-y-4">
      <div className="rounded-2xl border border-emerald-200 bg-emerald-50/80 p-5 text-emerald-950">
        <p className="text-xs font-bold uppercase tracking-wider text-emerald-700">
          {txt('Simple Fertilizer Guide (No Soil Report Needed)', 'సులభ ఎరువుల సూచన (రిపోర్ట్ అవసరం లేదు)', language)}
        </p>
        <h3 className="mt-1 text-2xl font-black">{sum?.headline}</h3>
        <p className="mt-2 text-sm leading-relaxed text-slate-800">{sum?.what_we_noticed}</p>
      </div>

      {sum?.items && (
        <div>
          <h4 className="mb-2 text-sm font-bold text-slate-800">
            🛍️ {txt('Fertilizers to Buy for Your Field', 'మీ పొలానికి అవసరమైన ఎరువులు', language)}
          </h4>
          <div className="grid gap-3 sm:grid-cols-3">
            {sum.items.map((item, idx) => (
              <div key={idx} className="rounded-xl border border-emerald-200 bg-white p-4 shadow-2xs">
                <p className="text-xs font-bold uppercase text-emerald-800">{item.name}</p>
                <p className="mt-2 text-base font-extrabold text-emerald-950">{item.amount}</p>
                <p className="mt-1.5 text-xs text-slate-600">{item.why}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {sum?.simple_steps && (
        <div>
          <h4 className="mb-2 text-sm font-bold text-slate-800">
            📅 {txt('When to Apply (3 Easy Steps)', 'ఎప్పుడు వేయాలి (3 సులభ దశలు)', language)}
          </h4>
          <div className="space-y-2">
            {sum.simple_steps.map((step, i) => (
              <div key={i} className="flex gap-3 rounded-xl border border-slate-200 bg-white p-3.5">
                <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-emerald-700 text-xs font-bold text-white">
                  {i + 1}
                </div>
                <p className="text-sm leading-relaxed text-slate-800">{step}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      {sum?.organic_tip && (
        <div className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-950">
          <b>🌿 {txt('Natural / Organic Tip', 'సహజ / సేంద్రీయ సలహా', language)}:</b> {sum.organic_tip}
        </div>
      )}

      <p className="rounded-xl border border-slate-200 bg-slate-50 p-3 text-xs leading-relaxed text-slate-700">
        {sum?.disclaimer}
      </p>

      {est && (
        <div className="rounded-xl border border-slate-200 bg-slate-50">
          <button
            type="button"
            onClick={() => setShowTech((v) => !v)}
            className="flex w-full items-center justify-between px-4 py-2.5 text-xs font-semibold text-slate-700"
          >
            <span>
              {txt(
                'Show estimated NPK values sent to AI fertilizer model',
                'AI ఎరువుల మోడల్‌కు పంపిన అంచనా NPK విలువలు చూడండి',
                language
              )}
            </span>
            {showTech ? <ChevronUp size={16} /> : <ChevronDown size={16} />}
          </button>
          {showTech && (
            <div className="grid grid-cols-2 gap-2 border-t border-slate-200 p-3 text-xs text-slate-700 sm:grid-cols-4">
              <div><b>Est. Soil N/P/K:</b> {est.N} / {est.P} / {est.K}</div>
              <div><b>Target N/P/K:</b> {result.target_npk?.N} / {result.target_npk?.P} / {result.target_npk?.K}</div>
              <div><b>Suitability:</b> {result.soil_suitability_percent}%</div>
              <div><b>Model:</b> {result.model_used}</div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

export function SymptomScreenResult({ result, language }) {
  const lang = language === 'te' ? 'te' : 'en';
  const sum = result.friendly_summary?.[lang] || result.friendly_summary?.en;

  return (
    <div className="mt-4 space-y-4">
      <div className="rounded-2xl border border-sky-200 bg-sky-50 p-5 text-slate-900">
        <p className="text-xs font-bold uppercase tracking-wider text-sky-700">
          {txt('Quick Symptom Guidance (General Screening)', 'లక్షణాల ఆధారిత ప్రాథమిక సలహా', language)}
        </p>
        <h3 className="mt-1 text-2xl font-black">{sum?.headline}</h3>
      </div>

      <div className="space-y-3">
        {(sum?.findings || []).map((f, i) => (
          <div key={i} className="rounded-xl border border-slate-200 bg-white p-4 space-y-1.5">
            <h4 className="text-base font-bold text-slate-900">• {f.symptom}</h4>
            <p className="text-sm text-slate-700">
              <b>{txt('Likely reason:', 'సాధారణ కారణం:', language)}</b> {f.possible_cause}
            </p>
            <p className="text-sm text-emerald-900">
              <b>{txt('Safe first step:', 'ముందుగా చేయవలసింది:', language)}</b> {f.safe_first_step}
            </p>
            <p className="text-xs text-amber-800">
              <b>{txt('Tip:', 'సూచన:', language)}</b> {f.when_to_get_help}
            </p>
          </div>
        ))}
      </div>

      {sum?.next_step && (
        <div className="rounded-xl border border-emerald-200 bg-emerald-50 p-3.5 text-sm text-emerald-950">
          📸 {sum.next_step}
        </div>
      )}

      <p className="rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs text-amber-950">
        {sum?.disclaimer}
      </p>
    </div>
  );
}
