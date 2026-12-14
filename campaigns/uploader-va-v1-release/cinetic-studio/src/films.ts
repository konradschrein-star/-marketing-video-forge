// Registered films in cinetic-studio: flagship 16:9 launch film + mobile 4:5 X-feed cut
import type React from 'react';
import { Film, duration } from './films/main/Film';
import { MobileFilm, mobileDuration } from './films/mobile/MobileFilm';
import {
  HookRopeZoomOutFilm,
  HookDonkeyZoomOutFilm,
  ropeZoomDuration,
  donkeyZoomDuration,
} from './films/teaser/HookZoomOutAutoUpload';
import {
  TonightKinetic9x16Film,
  TonightKinetic1x1Film,
  tonightKineticDuration,
} from './films/teaser/TonightKineticTeaser';
import {
  AuraBest9x16Film,
  AuraBest1x1Film,
  auraBestDuration,
} from './films/teaser/AuraBestInWorldKinetic';
import {
  PeakHybridPalantirFilm,
  PeakHybridMoneyFilm,
  peakPalantirDuration,
  peakMoneyDuration,
} from './films/teaser/PeakHybrid1x1';
import {
  Uploader3DLaunchCore,
  uploader3dDuration,
} from './films/launch3d/Uploader3DLaunch';
import {
  Valken3DLaunchCore,
  valken3dDuration,
} from './films/launch3d/Valken3DLaunch';
import {
  ValkenAuditReelFilm,
  valkenAuditDuration,
} from './films/launch3d/ValkenAuditReel';
import { ReelType, reelTypeDuration } from './films/library/ReelType';
import { ReelTurns, reelTurnsDuration } from './films/library/ReelTurns';
import { ReelFx, reelFxDuration } from './films/library/ReelFx';
import { ReelCamera, reelCameraDuration } from './films/library/ReelCamera';
import { ReelUi, reelUiDuration } from './films/library/ReelUi';
import { ReelHosts, reelHostsDuration } from './films/library/ReelHosts';
import { ReelObjects, reelObjectsDuration } from './films/library/ReelObjects';
import { ReelGrounds, reelGroundsDuration } from './films/library/ReelGrounds';
import { ReelDesigns, reelDesignsDuration } from './films/library/ReelDesigns';

export const FILMS: Record<string, { component: React.FC; duration: number; fps: number; width?: number; height?: number }> = {
  main: { component: Film, duration, fps: 30, width: 1920, height: 1080 },
  mobile: { component: MobileFilm, duration: mobileDuration, fps: 30, width: 1080, height: 1350 },
  'rope-zoomout': { component: HookRopeZoomOutFilm, duration: ropeZoomDuration, fps: 60, width: 1080, height: 1350 },
  'donkey-zoomout': { component: HookDonkeyZoomOutFilm, duration: donkeyZoomDuration, fps: 60, width: 1080, height: 1350 },
  'tonight-kinetic-9x16': { component: TonightKinetic9x16Film, duration: tonightKineticDuration, fps: 60, width: 1080, height: 1920 },
  'tonight-kinetic-1x1': { component: TonightKinetic1x1Film, duration: tonightKineticDuration, fps: 60, width: 1080, height: 1080 },
  'aura-best-9x16': { component: AuraBest9x16Film, duration: auraBestDuration, fps: 60, width: 1080, height: 1920 },
  'aura-best-1x1': { component: AuraBest1x1Film, duration: auraBestDuration, fps: 60, width: 1080, height: 1080 },
  'peak-hybrid-palantir': { component: PeakHybridPalantirFilm, duration: peakPalantirDuration, fps: 60, width: 1080, height: 1080 },
  'peak-hybrid-money': { component: PeakHybridMoneyFilm, duration: peakMoneyDuration, fps: 60, width: 1080, height: 1080 },
  'uploader-3d-1x1': { component: Uploader3DLaunchCore, duration: uploader3dDuration, fps: 60, width: 1080, height: 1080 },
  'uploader-3d-16x9': { component: Uploader3DLaunchCore, duration: uploader3dDuration, fps: 60, width: 1920, height: 1080 },
  'valken-3d-1x1': { component: Valken3DLaunchCore, duration: valken3dDuration, fps: 60, width: 1080, height: 1080 },
  'valken-3d-16x9': { component: Valken3DLaunchCore, duration: valken3dDuration, fps: 60, width: 1920, height: 1080 },
  'valken-audit-4x5': { component: ValkenAuditReelFilm, duration: valkenAuditDuration, fps: 60, width: 1080, height: 1350 },
  'library-type': { component: ReelType, duration: reelTypeDuration, fps: 30 },
  'library-turns': { component: ReelTurns, duration: reelTurnsDuration, fps: 30 },
  'library-fx': { component: ReelFx, duration: reelFxDuration, fps: 30 },
  'library-camera': { component: ReelCamera, duration: reelCameraDuration, fps: 30 },
  'library-ui': { component: ReelUi, duration: reelUiDuration, fps: 30 },
  'library-hosts': { component: ReelHosts, duration: reelHostsDuration, fps: 30 },
  'library-objects': { component: ReelObjects, duration: reelObjectsDuration, fps: 30 },
  'library-grounds': { component: ReelGrounds, duration: reelGroundsDuration, fps: 30 },
  'library-designs': { component: ReelDesigns, duration: reelDesignsDuration, fps: 30 },
};
