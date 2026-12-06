import React from 'react';
import {
  AbsoluteFill,
  Easing,
  Img,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';

// Palet "Clean Pink Pop" (perkiraan dari video referensi; ganti sesuai permintaan user)
export const palette = {
  bg: '#FFF1EE',
  ink: '#1A1A1A',
  gray: '#8A8A8A',
  red: '#E5122D',
  ringPink: '#FFB3C0',
  magenta: '#F0239B',
  yellow: '#FFE600',
  blue: '#1F8BFF',
  black: '#000000',
};

export const fonts = {
  serif: '"Playfair Display", Georgia, "Times New Roman", serif',
  sans: '"Inter", "Helvetica Neue", Arial, sans-serif',
};

const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

// Ukuran huruf menyesuaikan panjang teks agar tidak keluar layar (lebar aman ±900 px)
export const fit = (text: string, base: number, maxChars: number): number => {
  const n = Math.max(1, (text ?? '').length);
  return Math.round(n <= maxChars ? base : Math.max(base * 0.45, (base * maxChars) / n));
};

const wrap: React.CSSProperties = {maxWidth: 920, textAlign: 'center', lineHeight: 1.1, overflowWrap: 'break-word'};

// Progres masuk 0 -> 1 dengan easing halus
const useIn = (frames = 8): number => {
  const f = useCurrentFrame();
  return interpolate(f, [0, frames], [0, 1], {...clamp, easing: Easing.out(Easing.cubic)});
};

const Light: React.FC<{children?: React.ReactNode}> = ({children}) => (
  <AbsoluteFill
    style={{
      backgroundColor: palette.bg,
      alignItems: 'center',
      justifyContent: 'center',
      fontFamily: fonts.sans,
      color: palette.ink,
    }}
  >
    {children}
  </AbsoluteFill>
);

const Dark: React.FC<{children?: React.ReactNode}> = ({children}) => (
  <AbsoluteFill
    style={{
      backgroundColor: palette.black,
      alignItems: 'center',
      justifyContent: 'center',
      fontFamily: fonts.serif,
      color: '#fff',
    }}
  >
    {children}
  </AbsoluteFill>
);

// Foto milik user (public/<file>). Tanpa file -> placeholder gradien netral.
const Photo: React.FC<{src?: string; size: number; round?: boolean; radius?: number}> = ({
  src,
  size,
  round,
  radius = 24,
}) => {
  const borderRadius = round ? '50%' : radius;
  if (src) {
    return (
      <Img
        src={staticFile(src)}
        style={{width: size, height: size, objectFit: 'cover', borderRadius}}
      />
    );
  }
  return (
    <div
      style={{
        width: size,
        height: size,
        borderRadius,
        background: 'linear-gradient(135deg, #FFD6DE, #C9D6FF)',
      }}
    />
  );
};

const Caption: React.FC<{text?: string; bottom?: number}> = ({text, bottom = 520}) =>
  text ? (
    <div style={{position: 'absolute', bottom, maxWidth: 900, textAlign: 'center', fontSize: 40, color: palette.gray}}>{text}</div>
  ) : null;

// ---------- Adegan ----------

export const TitleCard: React.FC<{text?: string; handle?: string}> = ({text, handle}) => {
  const k = useIn(12);
  return (
    <Dark>
      <div style={{fontSize: 64, opacity: k}}>{text}</div>
      {handle ? (
        <div style={{position: 'absolute', bottom: 300, fontSize: 28, color: '#777'}}>{handle}</div>
      ) : null}
    </Dark>
  );
};

export const EndCard: React.FC<{lead?: string; handle: string}> = ({lead = 'follow', handle}) => {
  const k = useIn(14);
  return (
    <Dark>
      <div style={{textAlign: 'center', opacity: k, filter: `blur(${(1 - k) * 8}px)`}}>
        <div style={{fontSize: 36, color: '#bbb'}}>{lead}</div>
        <div style={{fontSize: 96}}>{handle}</div>
      </div>
    </Dark>
  );
};

export const Typewriter: React.FC<{text: string; charFrames?: number; size?: number}> = ({
  text,
  charFrames = 2,
  size,
}) => {
  const f = useCurrentFrame();
  const n = Math.min(text.length, Math.floor(f / charFrames));
  const fs = size ?? fit(text, 120, 13);
  const cursorOn = Math.floor(f / 8) % 2 === 0;
  return (
    <Light>
      <div style={{...wrap, fontSize: fs, fontWeight: 500}}>
        {text.slice(0, n)}
        <span style={{opacity: cursorOn ? 1 : 0}}>|</span>
      </div>
    </Light>
  );
};

export const InputBox: React.FC<{text: string; size?: number}> = ({text, size}) => {
  const k = useIn(8);
  return (
    <Light>
      <div
        style={{
          padding: '28px 72px',
          borderRadius: 32,
          background: '#fff',
          border: '2px solid #E6D8D4',
          ...wrap,
          maxWidth: 940,
          fontSize: size ?? fit(text, 110, 11),
          opacity: k,
          transform: `scale(${0.92 + 0.08 * k})`,
        }}
      >
        {text}
      </div>
    </Light>
  );
};

export const RecordButton: React.FC<{caption?: string}> = ({caption}) => {
  const f = useCurrentFrame();
  return (
    <Light>
      <div style={{position: 'relative', width: 760, height: 760}}>
        {[0, 1, 2].map((i) => {
          const t = ((f + i * 10) % 30) / 30;
          const s = 360 + t * 380;
          return (
            <div
              key={i}
              style={{
                position: 'absolute',
                left: '50%',
                top: '50%',
                width: s,
                height: s,
                marginLeft: -s / 2,
                marginTop: -s / 2,
                borderRadius: '50%',
                background: palette.ringPink,
                opacity: (1 - t) * 0.55,
              }}
            />
          );
        })}
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: '50%',
            width: 360,
            height: 360,
            marginLeft: -180,
            marginTop: -180,
            borderRadius: '50%',
            background: palette.red,
          }}
        />
      </div>
      <Caption text={caption} />
    </Light>
  );
};

export const VoiceNote: React.FC<{caption?: string}> = ({caption}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const bars = 36;
  const dotOn = Math.floor(f / 10) % 2 === 0;
  return (
    <Light>
      <div style={{display: 'flex', alignItems: 'center', gap: 28}}>
        <div style={{display: 'flex', alignItems: 'center', gap: 8, height: 160}}>
          {Array.from({length: bars}).map((_, i) => {
            const h = 16 + Math.abs(Math.sin(i * 0.9 + f * 0.35)) * 130 * (0.5 + 0.5 * Math.sin(i * 0.37 + 1));
            return (
              <div
                key={i}
                style={{width: 10, height: h, borderRadius: 5, background: palette.red}}
              />
            );
          })}
        </div>
        <div style={{fontSize: 36, color: palette.red, fontVariantNumeric: 'tabular-nums'}}>
          0:0{Math.min(9, Math.floor(f / fps))}
        </div>
        <div
          style={{
            width: 28,
            height: 28,
            borderRadius: '50%',
            background: palette.red,
            opacity: dotOn ? 1 : 0.2,
          }}
        />
      </div>
      <Caption text={caption} />
    </Light>
  );
};

export const BlurWord: React.FC<{text: string; color?: string; size?: number}> = ({
  text,
  color = palette.gray,
  size,
}) => {
  const k = useIn(10);
  return (
    <Light>
      <div style={{...wrap, fontSize: size ?? fit(text, 120, 13), color, opacity: k, filter: `blur(${(1 - k) * 14}px)`}}>{text}</div>
    </Light>
  );
};

export const Selection: React.FC<{text: string; photo?: string}> = ({text, photo}) => {
  const k = useIn(10);
  return (
    <Light>
      {photo !== undefined ? (
        <div style={{position: 'absolute', right: 110, bottom: 560, filter: 'blur(10px)', opacity: 0.8}}>
          <Photo src={photo || undefined} size={300} radius={16} />
        </div>
      ) : null}
      <div style={{...wrap, position: 'relative', fontSize: fit(text, 130, 11), fontWeight: 700, color: palette.blue}}>
        <div
          style={{
            position: 'absolute',
            left: -16,
            top: 6,
            bottom: 6,
            width: `calc(${k * 100}% + 32px)`,
            background: 'rgba(31,139,255,0.30)',
          }}
        />
        <span style={{position: 'relative'}}>{text}</span>
      </div>
    </Light>
  );
};

export const Bubbles: React.FC<{texts: string[]}> = ({texts}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const slots = [
    {x: -140, y: -260, r: -8},
    {x: 110, y: 20, r: 6},
    {x: -110, y: 300, r: -4},
    {x: 130, y: -110, r: 9},
  ];
  return (
    <Light>
      {texts.map((t, i) => {
        const s = spring({frame: f - i * 5, fps, config: {damping: 11, stiffness: 170}});
        const p = slots[i % slots.length];
        return (
          <div
            key={i}
            style={{
              position: 'absolute',
              left: '50%',
              top: '50%',
              transform: `translate(-50%, -50%) translate(${p.x}px, ${p.y}px) rotate(${p.r * s}deg) scale(${s})`,
              background: palette.blue,
              color: '#fff',
              fontSize: fit(t, 84, 12),
              fontWeight: 600,
              padding: '26px 56px',
              borderRadius: 64,
              whiteSpace: 'nowrap',
            }}
          >
            {t}
          </div>
        );
      })}
    </Light>
  );
};

type MarkerColor = 'magenta' | 'yellow';
const markerBg = (c: MarkerColor) => (c === 'yellow' ? palette.yellow : palette.magenta);
const markerFg = (c: MarkerColor) => (c === 'yellow' ? '#000' : '#fff');

export const MarkerWord: React.FC<{text: string; color?: MarkerColor}> = ({text, color = 'magenta'}) => {
  const k = useIn(6);
  // Lapisan bawah: teks gelap. Lapisan atas: stabilo + teks terang, dibuka dari kiri sesuai k.
  // Dengan begitu huruf selalu terbaca di setiap frame sapuan.
  return (
    <Light>
      <div
        style={{
          position: 'relative',
          ...wrap,
          padding: '0 24px',
          fontSize: fit(text, 150, 9),
          fontWeight: 800,
          filter: `blur(${(1 - k) * 10}px)`,
        }}
      >
        <span style={{color: palette.ink}}>{text}</span>
        <div
          style={{
            position: 'absolute',
            inset: 0,
            padding: '0 24px',
            clipPath: `inset(0 ${(1 - k) * 100}% 0 0)`,
          }}
        >
          <div style={{position: 'absolute', left: 0, right: 0, top: 10, bottom: 10, background: markerBg(color)}} />
          <span style={{position: 'relative', color: markerFg(color)}}>{text}</span>
        </div>
      </div>
    </Light>
  );
};

export const MarkerPhrase: React.FC<{parts: {text: string; color: MarkerColor}[]}> = ({parts}) => {
  const f = useCurrentFrame();
  const k = useIn(8);
  const underline = interpolate(f, [4, 18], [0, 100], {...clamp, easing: Easing.out(Easing.cubic)});
  return (
    <Light>
      <div style={{...wrap, fontSize: fit(parts.map((p) => p.text).join(' '), 128, 12), lineHeight: 1.3, fontWeight: 800, opacity: k}}>
        {parts.map((p, i) => (
          <span
            key={i}
            style={{
              display: 'inline-block',
              margin: '0 10px',
              padding: '0 22px',
              background: markerBg(p.color),
              color: markerFg(p.color),
            }}
          >
            {p.text}
          </span>
        ))}
        <div style={{height: 8, marginTop: 30, width: `${underline}%`, background: palette.magenta}} />
      </div>
    </Light>
  );
};

export const ColorWipe: React.FC<{color?: string; frames?: number}> = ({color = palette.yellow, frames = 12}) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [0, frames * 0.5, frames], [-100, 0, 100], {...clamp, easing: Easing.inOut(Easing.cubic)});
  return (
    <Light>
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background: color,
          transform: `translateX(${x}%)`,
          filter: 'blur(6px)',
        }}
      />
    </Light>
  );
};

const Icon: React.FC<{kind: 'heart' | 'comment' | 'share'; color?: string; size?: number}> = ({
  kind,
  color = palette.ink,
  size = 56,
}) => (
  <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke={color} strokeWidth={1.8}>
    {kind === 'heart' ? (
      <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
    ) : kind === 'comment' ? (
      <circle cx="12" cy="12" r="9" />
    ) : (
      <polygon points="3,11 21,3 14,21 11,13" />
    )}
  </svg>
);

export const InstaPost: React.FC<{caption?: string; username?: string; photo?: string}> = ({
  caption,
  username = 'akun.contoh',
  photo,
}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 14, stiffness: 140}});
  return (
    <Light>
      <div
        style={{
          width: 820,
          background: '#fff',
          borderRadius: 24,
          boxShadow: '0 30px 80px rgba(0,0,0,0.12)',
          overflow: 'hidden',
          transform: `translateY(${(1 - s) * 140}px) rotate(${(1 - s) * -3}deg)`,
          opacity: Math.min(1, s * 1.4),
        }}
      >
        <div style={{display: 'flex', alignItems: 'center', gap: 20, padding: 24}}>
          <Photo src={photo} size={64} round />
          <div style={{fontSize: 34, fontWeight: 600}}>{username}</div>
        </div>
        <Photo src={photo} size={820} radius={0} />
        <div style={{display: 'flex', gap: 28, padding: '20px 24px 8px'}}>
          <Icon kind="heart" />
          <Icon kind="comment" />
          <Icon kind="share" />
        </div>
        <div style={{padding: '0 24px 28px', fontSize: 32}}>{caption}</div>
      </div>
    </Light>
  );
};

export const AvatarIcons: React.FC<{text?: string; photo?: string}> = ({text, photo}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 12, stiffness: 150}});
  return (
    <Light>
      <div style={{textAlign: 'center', transform: `scale(${0.7 + 0.3 * s})`, opacity: s}}>
        <div style={{fontSize: 52, marginBottom: 32}}>{text}</div>
        <Photo src={photo} size={240} round />
        <div style={{display: 'flex', justifyContent: 'center', gap: 56, marginTop: 40, fontSize: 52, color: palette.gray}}>
          <span>♫</span>
          <span>?</span>
          <span>◉</span>
        </div>
      </div>
    </Light>
  );
};

export const PhotoHeart: React.FC<{caption?: string; photo?: string}> = ({caption, photo}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const pop = spring({frame: f - 6, fps, config: {damping: 8, stiffness: 200}});
  return (
    <Light>
      <div style={{position: 'relative'}}>
        <Photo src={photo} size={560} radius={12} />
        <div
          style={{
            position: 'absolute',
            left: '50%',
            top: '50%',
            transform: `translate(-50%, -50%) scale(${pop})`,
          }}
        >
          <svg width={240} height={240} viewBox="0 0 24 24" fill={palette.magenta}>
            <path d="M12 21.35l-1.45-1.32C5.4 15.36 2 12.28 2 8.5 2 5.42 4.42 3 7.5 3c1.74 0 3.41.81 4.5 2.09C13.09 3.81 14.76 3 16.5 3 19.58 3 22 5.42 22 8.5c0 3.78-3.4 6.86-8.55 11.54L12 21.35z" />
          </svg>
        </div>
      </div>
      <Caption text={caption} bottom={560} />
    </Light>
  );
};

export const Swoosh: React.FC<{caption?: string}> = ({caption}) => {
  const k = useIn(10);
  return (
    <Light>
      <div
        style={{
          width: `${k * 640}px`,
          height: 18,
          borderRadius: 9,
          background: `linear-gradient(90deg, transparent, ${palette.magenta})`,
          filter: 'blur(3px)',
        }}
      />
      <Caption text={caption} />
    </Light>
  );
};

export const BlankCursor: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <Light>
      <div style={{fontSize: 140, opacity: Math.floor(f / 8) % 2 === 0 ? 1 : 0}}>|</div>
    </Light>
  );
};

// Registri tipe adegan -> komponen (nama dipakai di timeline.json)
export const scenes = {
  titleCard: TitleCard,
  endCard: EndCard,
  typewriter: Typewriter,
  inputBox: InputBox,
  recordButton: RecordButton,
  voiceNote: VoiceNote,
  blurWord: BlurWord,
  selection: Selection,
  bubbles: Bubbles,
  markerWord: MarkerWord,
  markerPhrase: MarkerPhrase,
  colorWipe: ColorWipe,
  instaPost: InstaPost,
  avatarIcons: AvatarIcons,
  photoHeart: PhotoHeart,
  swoosh: Swoosh,
  blankCursor: BlankCursor,
} as const;

export type SceneType = keyof typeof scenes;
