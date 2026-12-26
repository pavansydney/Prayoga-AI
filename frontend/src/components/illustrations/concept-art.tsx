/** Original flat vector scenes, one per concept. Decorative: the question text carries the meaning. */

const C = {
  indigo: "#4F46E5",
  indigoSoft: "#A5B4FC",
  navy: "#0F172A",
  teal: "#14B8A6",
  tealSoft: "#99F6E4",
  orange: "#F97316",
  orangeSoft: "#FED7AA",
  green: "#22C55E",
  red: "#B91C1C",
  white: "#FFFFFF",
  slate: "#CBD5E1",
};

const BACKDROPS: Record<string, string> = {
  "unit-rates": "#EEF2FF",
  percentages: "#FFF7ED",
  "speed-time": "#ECFEFF",
  pythagoras: "#F5F3FF",
  "circle-area": "#FFF7ED",
  rotation: "#EEF2FF",
  "electrical-energy": "#FEFCE8",
  "pressure-boiling": "#FFF1F2",
  "heat-transfer": "#F0FDFA",
  friction: "#F1F5F9",
  "light-shadows": "#FFFBEB",
  airflow: "#F0FDF4",
};

const SCENES: Record<string, React.ReactNode> = {
  "unit-rates": (
    <>
      <ellipse cx="160" cy="158" rx="120" ry="8" fill={C.slate} opacity="0.6" />
      <rect x="92" y="62" width="50" height="94" rx="14" fill={C.indigo} />
      <rect x="106" y="44" width="22" height="20" rx="4" fill={C.navy} />
      <rect x="100" y="90" width="34" height="34" rx="6" fill={C.white} />
      <text x="117" y="112" textAnchor="middle" fontSize="14" fontWeight="700" fill={C.indigo}>A</text>
      <rect x="180" y="36" width="60" height="120" rx="16" fill={C.teal} />
      <rect x="198" y="16" width="24" height="22" rx="4" fill={C.navy} />
      <rect x="190" y="74" width="40" height="44" rx="6" fill={C.white} />
      <text x="210" y="102" textAnchor="middle" fontSize="16" fontWeight="700" fill="#0F766E">B</text>
      <circle cx="60" cy="52" r="20" fill={C.orange} />
      <text x="60" y="59" textAnchor="middle" fontSize="19" fontWeight="700" fill={C.white}>₹</text>
    </>
  ),
  percentages: (
    <>
      <path d="M70 40h100l70 56-70 56H70a12 12 0 0 1-12-12V52a12 12 0 0 1 12-12z" fill={C.orange} />
      <circle cx="190" cy="96" r="9" fill={C.white} />
      <text x="115" y="112" textAnchor="middle" fontSize="46" fontWeight="800" fill={C.white}>%</text>
      <circle cx="252" cy="44" r="18" fill={C.indigo} />
      <text x="252" y="49" textAnchor="middle" fontSize="12" fontWeight="700" fill={C.white}>-20</text>
      <circle cx="270" cy="140" r="14" fill={C.teal} />
      <text x="270" y="145" textAnchor="middle" fontSize="11" fontWeight="700" fill={C.white}>-10</text>
    </>
  ),
  "speed-time": (
    <>
      <path d="M40 140 C 90 60, 150 170, 200 100 S 260 50, 280 48" fill="none" stroke={C.slate} strokeWidth="16" strokeLinecap="round" />
      <path className="art-drift" d="M40 140 C 90 60, 150 170, 200 100 S 260 50, 280 48" fill="none" stroke={C.indigo} strokeWidth="4" strokeLinecap="round" />
      <circle cx="40" cy="140" r="11" fill={C.teal} stroke={C.white} strokeWidth="4" />
      <path d="M280 14c-13 0-22 9-22 21 0 15 22 34 22 34s22-19 22-34c0-12-9-21-22-21z" fill={C.orange} />
      <circle cx="280" cy="35" r="8" fill={C.white} />
      <circle cx="80" cy="46" r="24" fill={C.white} stroke={C.navy} strokeWidth="4" />
      <path d="M80 32v15l10 7" fill="none" stroke={C.navy} strokeWidth="4" strokeLinecap="round" />
    </>
  ),
  pythagoras: (
    <>
      <path d="M70 146h180V40z" fill={C.indigoSoft} opacity="0.55" />
      <path d="M70 146h180V40z" fill="none" stroke={C.indigo} strokeWidth="5" strokeLinejoin="round" />
      <path d="M232 146v-18h18" fill="none" stroke={C.indigo} strokeWidth="4" />
      <path d="M70 146 250 40" stroke={C.orange} strokeWidth="7" strokeLinecap="round" />
      <circle cx="70" cy="146" r="8" fill={C.navy} />
      <circle cx="250" cy="40" r="8" fill={C.navy} />
      <text x="142" y="84" fontSize="20" fontWeight="800" fill={C.orange}>?</text>
    </>
  ),
  "circle-area": (
    <>
      <circle cx="120" cy="92" r="66" fill="#F59E0B" />
      <circle cx="120" cy="92" r="55" fill="#FDE68A" />
      {[[100, 66], [142, 74], [96, 108], [134, 116], [122, 92]].map(([x, y]) => (
        <circle key={`${x}-${y}`} cx={x} cy={y} r="9" fill="#DC2626" />
      ))}
      <path d="M120 92h66" stroke={C.navy} strokeWidth="4" strokeDasharray="6 5" />
      <circle cx="240" cy="64" r="30" fill="#F59E0B" />
      <circle cx="240" cy="64" r="23" fill="#FDE68A" />
      <circle cx="248" cy="132" r="30" fill="#F59E0B" />
      <circle cx="248" cy="132" r="23" fill="#FDE68A" />
    </>
  ),
  rotation: (
    <>
      <rect x="156" y="0" width="8" height="54" fill={C.navy} />
      <g className="art-spin">
        {[0, 120, 240].map((angle) => (
          <ellipse key={angle} cx="160" cy="48" rx="16" ry="46" fill={C.indigo} transform={`rotate(${angle} 160 92)`} />
        ))}
        {/* keeps the bounding box centred on the hub so the blades spin in place */}
        <circle cx="160" cy="92" r="90" fill="none" />
      </g>
      <circle cx="160" cy="92" r="18" fill={C.orange} />
      <circle cx="160" cy="92" r="6" fill={C.white} />
    </>
  ),
  "electrical-energy": (
    <>
      <circle cx="110" cy="78" r="46" fill="#FDE047" />
      <path d="M96 118h28v22a8 8 0 0 1-8 8h-12a8 8 0 0 1-8-8z" fill={C.navy} />
      <path d="M118 46 96 84h16l-8 30 28-44h-18z" fill={C.orange} />
      <rect x="188" y="44" width="92" height="104" rx="14" fill={C.indigo} />
      <rect x="200" y="58" width="68" height="28" rx="6" fill={C.tealSoft} />
      <text x="234" y="78" textAnchor="middle" fontSize="15" fontWeight="700" fill={C.navy}>kWh</text>
      <circle cx="214" cy="116" r="10" fill={C.white} />
      <circle cx="254" cy="116" r="10" fill={C.orange} />
    </>
  ),
  "pressure-boiling": (
    <>
      <rect x="92" y="78" width="136" height="74" rx="20" fill={C.indigo} />
      <rect x="84" y="66" width="152" height="18" rx="9" fill={C.navy} />
      <rect x="230" y="84" width="54" height="14" rx="7" fill={C.navy} />
      <rect x="150" y="46" width="20" height="22" rx="5" fill={C.orange} />
      {[134, 160, 186].map((x) => (
        <path key={x} className="art-drift" d={`M${x} 42c-10-10 10-16 0-28`} fill="none" stroke="#94A3B8" strokeWidth="5" strokeLinecap="round" />
      ))}
      <path d="M118 170c0-10 12-10 12-20 8 8 10 20 0 20zm36 0c0-10 12-10 12-20 8 8 10 20 0 20zm36 0c0-10 12-10 12-20 8 8 10 20 0 20z" fill={C.orange} />
    </>
  ),
  "heat-transfer": (
    <>
      <rect x="112" y="18" width="92" height="148" rx="14" fill={C.teal} />
      <path d="M112 72h92" stroke={C.white} strokeWidth="5" />
      <rect x="126" y="36" width="7" height="22" rx="3" fill={C.white} />
      <rect x="126" y="90" width="7" height="34" rx="3" fill={C.white} />
      {[52, 90, 128].map((y) => (
        <path key={y} className="art-drift" d={`M212 ${y}c14-12 24 12 40 0s22 8 34 0`} fill="none" stroke={C.orange} strokeWidth="6" strokeLinecap="round" />
      ))}
      <path d="M66 70v44M47 81l38 22M47 103l38-22" stroke={C.indigo} strokeWidth="5" strokeLinecap="round" />
    </>
  ),
  friction: (
    <>
      <circle cx="140" cy="90" r="70" fill={C.navy} />
      <circle cx="140" cy="90" r="40" fill={C.slate} />
      <circle cx="140" cy="90" r="12" fill={C.indigo} />
      {Array.from({ length: 12 }, (_, i) => (
        <rect key={i} x="136" y="21" width="8" height="18" rx="3" fill="#475569" transform={`rotate(${i * 30} 140 90)`} />
      ))}
      <path d="M30 164h260" stroke="#64748B" strokeWidth="6" strokeLinecap="round" />
      {[[230, 120], [252, 98], [262, 136]].map(([x, y]) => (
        <path key={`${x}-${y}`} d={`M${x} ${y}c8 12 10 16 0 20-10-4-8-8 0-20z`} fill="#38BDF8" />
      ))}
    </>
  ),
  "light-shadows": (
    <>
      <circle cx="66" cy="46" r="26" fill="#FBBF24" />
      <path d="M20 150h280" stroke={C.navy} strokeWidth="5" strokeLinecap="round" />
      <path d="M160 146 262 154 160 154z" fill="#64748B" opacity="0.55" />
      <rect x="152" y="66" width="14" height="84" rx="6" fill={C.indigo} />
      <path className="art-drift" d="M84 56 258 148" stroke={C.orange} strokeWidth="3" fill="none" />
    </>
  ),
  airflow: (
    <>
      {[46, 72, 112, 140].map((y, i) => (
        <path key={y} className="art-drift" d={`M20 ${y} C 100 ${y + (i < 2 ? -26 : 14)}, 200 ${y + (i < 2 ? -26 : 14)}, 300 ${y}`} fill="none" stroke={C.teal} strokeWidth="4" strokeLinecap="round" />
      ))}
      <circle cx="160" cy="92" r="42" fill={C.red} />
      <path d="M130 64c20 16 40 40 60 56" fill="none" stroke={C.white} strokeWidth="5" strokeDasharray="3 5" />
      <path d="M160 140v26m-9-10 9 10 9-10" fill="none" stroke={C.orange} strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" />
    </>
  ),
};

/** Scenes for challenges whose setting differs from the concept's default picture. */
const CHALLENGE_SCENES: Record<string, React.ReactNode> = {
  "unit-rates-scoreboard": (
    <>
      <rect x="50" y="30" width="220" height="108" rx="14" fill={C.navy} />
      <text x="82" y="70" fontSize="16" fontWeight="700" fill={C.tealSoft}>RUNS</text>
      <text x="200" y="70" fontSize="16" fontWeight="700" fill={C.orangeSoft}>OVERS</text>
      <text x="82" y="116" fontSize="40" fontWeight="800" fill={C.white}>96</text>
      <text x="200" y="116" fontSize="40" fontWeight="800" fill={C.white}>12</text>
      <path d="M100 138v30M220 138v30" stroke={C.navy} strokeWidth="8" />
    </>
  ),
  "unit-rates-u": (
    <>
      <rect x="112" y="16" width="96" height="150" rx="18" fill={C.navy} />
      <rect x="120" y="30" width="80" height="118" rx="8" fill={C.white} />
      <rect x="132" y="102" width="14" height="34" rx="3" fill={C.indigo} />
      <rect x="153" y="82" width="14" height="54" rx="3" fill={C.teal} />
      <rect x="174" y="62" width="14" height="74" rx="3" fill={C.orange} />
      <text x="160" y="52" textAnchor="middle" fontSize="15" fontWeight="800" fill={C.navy}>GB</text>
    </>
  ),
  "rotation-u": (
    <>
      <path d="M160 158C90 112 72 78 90 52c18-24 52-20 70 6 18-26 52-30 70-6 18 26 0 60-70 106z" fill="#E11D48" />
      <path className="art-drift" d="M40 96h70l14-26 22 56 20-44 12 14h102" fill="none" stroke={C.white} strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" />
    </>
  ),
};

export function ConceptArt({ concept, challenge, className }: { concept: string; challenge?: string; className?: string }) {
  return (
    <svg viewBox="0 0 320 180" className={className} aria-hidden="true" focusable="false">
      <rect width="320" height="180" fill={BACKDROPS[concept] ?? "#EEF2FF"} />
      {CHALLENGE_SCENES[challenge ?? ""] ?? SCENES[concept] ?? SCENES["unit-rates"]}
    </svg>
  );
}

/** Live scene for the shadow slider: the sun tracks the chosen hour and the shadow follows. */
export function ShadowScene({ hour, className }: { hour: number; className?: string }) {
  const angle = ((hour - 6) / 12) * Math.PI;
  const sunX = 160 - Math.cos(angle) * 120;
  const sunY = 140 - Math.sin(angle) * 115;
  const elevation = Math.max(Math.sin(angle), 0.12);
  const shadow = Math.min((Math.cos(angle) / elevation) * 40, 130);
  return (
    <svg viewBox="0 0 320 180" className={className} aria-hidden="true">
      <rect width="320" height="180" fill="#FFFBEB" />
      <circle cx={sunX} cy={sunY} r="18" fill="#FBBF24" />
      <path d="M10 150h300" stroke={C.navy} strokeWidth="4" strokeLinecap="round" />
      <path d={`M160 148 L ${160 + shadow} 156 L 160 156 z`} fill="#64748B" opacity="0.6" />
      <circle cx="160" cy="92" r="11" fill={C.indigo} />
      <rect x="150" y="104" width="20" height="46" rx="8" fill={C.indigo} />
    </svg>
  );
}
