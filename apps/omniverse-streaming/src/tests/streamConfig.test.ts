import { strictEqual } from 'node:assert';
import { resolveStreamSettings } from '../config/streamConfig';

describe('resolveStreamSettings', () => {
    it('uses local defaults in development', () => {
        const result = resolveStreamSettings({}, false);

        strictEqual(result.ok, true);
        if (result.ok) {
            strictEqual(result.settings.signalingServer, '127.0.0.1');
            strictEqual(result.settings.width, 1920);
            strictEqual(result.settings.height, 1080);
            strictEqual(result.settings.fps, 60);
        }
    });

    it('uses an explicitly configured signaling server and stream profile', () => {
        const result = resolveStreamSettings(
            {
                VITE_OMNI_SIGNALING_SERVER: '  10.0.0.25  ',
                VITE_OMNI_STREAM_WIDTH: '1280',
                VITE_OMNI_STREAM_HEIGHT: '720',
                VITE_OMNI_STREAM_FPS: '30',
            },
            false
        );

        strictEqual(result.ok, true);
        if (result.ok) {
            strictEqual(result.settings.signalingServer, '10.0.0.25');
            strictEqual(result.settings.width, 1280);
            strictEqual(result.settings.height, 720);
            strictEqual(result.settings.fps, 30);
        }
    });

    it('rejects production configuration without a signaling server', () => {
        const result = resolveStreamSettings({}, true);

        strictEqual(result.ok, false);
        if (!result.ok) {
            strictEqual(
                result.error,
                'STREAM CONFIGURATION ERROR: set VITE_OMNI_SIGNALING_SERVER before building for production.'
            );
        }
    });

    it('rejects invalid stream dimensions and frame rates', () => {
        const result = resolveStreamSettings(
            {
                VITE_OMNI_SIGNALING_SERVER: 'stream.example.internal',
                VITE_OMNI_STREAM_WIDTH: '1920px',
            },
            true
        );

        strictEqual(result.ok, false);
        if (!result.ok) {
            strictEqual(
                result.error,
                'STREAM CONFIGURATION ERROR: VITE_OMNI_STREAM_WIDTH must be a positive integer (VITE_OMNI_STREAM_WIDTH).'
            );
        }
    });
});
