export interface StreamEnvironment {
    VITE_OMNI_SIGNALING_SERVER?: string;
    VITE_OMNI_STREAM_WIDTH?: string;
    VITE_OMNI_STREAM_HEIGHT?: string;
    VITE_OMNI_STREAM_FPS?: string;
}

export interface StreamSettings {
    signalingServer: string;
    width: number;
    height: number;
    fps: number;
}

export type StreamSettingsResult =
    | { ok: true; settings: StreamSettings }
    | { ok: false; error: string };

function parsePositiveInteger(
    key: string,
    rawValue: string | undefined,
    defaultValue: number
): number | string {
    if (rawValue === undefined || rawValue.trim() === '') {
        return defaultValue;
    }

    const value = rawValue.trim();
    if (!/^\d+$/.test(value)) {
        return `${key} must be a positive integer`;
    }

    const parsed = Number(value);
    if (!Number.isSafeInteger(parsed) || parsed <= 0) {
        return `${key} must be a positive integer`;
    }

    return parsed;
}

export function resolveStreamSettings(
    env: StreamEnvironment,
    isProduction: boolean
): StreamSettingsResult {
    const signalingServer = env.VITE_OMNI_SIGNALING_SERVER?.trim();

    if (isProduction && !signalingServer) {
        return {
            ok: false,
            error: 'STREAM CONFIGURATION ERROR: set VITE_OMNI_SIGNALING_SERVER before building for production.',
        };
    }

    const width = parsePositiveInteger(
        'VITE_OMNI_STREAM_WIDTH',
        env.VITE_OMNI_STREAM_WIDTH,
        1920
    );
    const height = parsePositiveInteger(
        'VITE_OMNI_STREAM_HEIGHT',
        env.VITE_OMNI_STREAM_HEIGHT,
        1080
    );
    const fps = parsePositiveInteger(
        'VITE_OMNI_STREAM_FPS',
        env.VITE_OMNI_STREAM_FPS,
        60
    );

    for (const [key, value] of [
        ['VITE_OMNI_STREAM_WIDTH', width],
        ['VITE_OMNI_STREAM_HEIGHT', height],
        ['VITE_OMNI_STREAM_FPS', fps],
    ] as const) {
        if (typeof value === 'string') {
            return { ok: false, error: `STREAM CONFIGURATION ERROR: ${value} (${key}).` };
        }
    }

    return {
        ok: true,
        settings: {
            signalingServer: signalingServer || '127.0.0.1',
            width: width as number,
            height: height as number,
            fps: fps as number,
        },
    };
}
