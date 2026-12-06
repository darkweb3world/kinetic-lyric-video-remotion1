import React from 'react';
import {AbsoluteFill, Audio, Sequence, staticFile, useVideoConfig} from 'remotion';
import {scenes, SceneType} from './scenes';

export type SceneDef = {
  id: string;
  startSec: number;
  endSec: number;
  type: SceneType;
  props?: Record<string, unknown>;
};

export type Timeline = {
  durationSec: number;
  fps?: number;
  /** nama file audio di folder public/, mis. "song.mp3". Kosongkan untuk video tanpa audio. */
  audio?: string;
  /** detik audio yang terdengar pada detik video 0 (negatif = audio tertunda) */
  audioStartSec?: number;
  scenes: SceneDef[];
};

export type MainProps = {timeline: Timeline};

export const Main: React.FC<MainProps> = ({timeline}) => {
  const {fps} = useVideoConfig();
  // audioStartSec = detik audio yang terdengar pada detik video 0.
  // Positif: potong awal audio. Negatif: audio mulai tertunda (mis. setelah kartu pembuka).
  const a = Math.round((timeline.audioStartSec ?? 0) * fps);
  const audio = timeline.audio ? (
    <Audio src={staticFile(timeline.audio)} trimBefore={a > 0 ? a : undefined} />
  ) : null;
  return (
    <AbsoluteFill style={{backgroundColor: '#000'}}>
      {audio && a < 0 ? <Sequence from={-a}>{audio}</Sequence> : audio}
      {timeline.scenes.map((s) => {
        const from = Math.round(s.startSec * fps);
        const dur = Math.max(1, Math.round((s.endSec - s.startSec) * fps));
        const Comp = (scenes[s.type] ?? scenes.blurWord) as React.FC<Record<string, unknown>>;
        return (
          <Sequence key={s.id} from={from} durationInFrames={dur}>
            <Comp {...(s.props ?? {})} />
          </Sequence>
        );
      })}
    </AbsoluteFill>
  );
};
