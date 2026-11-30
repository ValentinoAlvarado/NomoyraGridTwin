/*
 * SPDX-FileCopyrightText: Copyright (c) 2025 NVIDIA CORPORATION & AFFILIATES. All rights reserved.
 * SPDX-License-Identifier: MIT
 *
 * Permission is hereby granted, free of charge, to any person obtaining a
 * copy of this software and associated documentation files (the "Software"),
 * to deal in the Software without restriction, including without limitation
 * the rights to use, copy, modify, merge, publish, distribute, sublicense,
 * and/or sell copies of the Software, and to permit persons to whom the
 * Software is furnished to do so, subject to the following conditions:
 *
 * The above copyright notice and this permission notice shall be included in
 * all copies or substantial portions of the Software.
 *
 * THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
 * IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
 * FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL
 * THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
 * LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
 * FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
 * DEALINGS IN THE SOFTWARE.
 */

import './index.css';
import { DirectConfig, StreamEvent, StreamType, EventAction, EventStatus } from '@nvidia/ov-web-rtc';
import ReactDOM from 'react-dom/client';
import OVAppStreamer from './react-component/OVAppStreamer';
import type { ViewProps } from './react-component/OVAppStreamConfig';
import { resolveStreamSettings } from './config/streamConfig';

interface AppState {
    streamReady: boolean;
    streamFailed: boolean;
    errorMessage: string;
}

class StreamingApp {
    private reactRoot: ReturnType<typeof ReactDOM.createRoot> | null = null;
    private state: AppState = {
        streamReady: false,
        streamFailed: false,
        errorMessage: 'FAILED TO CONNECT TO STREAM',
    };

    private updateUI() {
        const reactStreamRoot = document.getElementById('react-stream-root');
        const loadingStreamMessage = document.getElementById('loading-stream-message');
        const errorMessage = document.getElementById('error-message');

        if (!reactStreamRoot || !loadingStreamMessage || !errorMessage) {
            console.error('Missing DOM elements');
            return;
        }

        const setDisplay = (element: HTMLElement, display: string) => {
            element.style.display = display;
        };

        if (this.state.streamFailed) {
            setDisplay(reactStreamRoot, 'none');
            setDisplay(loadingStreamMessage, 'none');
            setDisplay(errorMessage, 'flex');

            const errorText = document.getElementById('error-message-text');
            if (errorText) {
                errorText.textContent = this.state.errorMessage;
            }
        } else if (this.state.streamReady) {
            setDisplay(reactStreamRoot, 'block');
            setDisplay(loadingStreamMessage, 'none');
            setDisplay(errorMessage, 'none');
        } else {
            setDisplay(reactStreamRoot, 'none');
            setDisplay(loadingStreamMessage, 'flex');
            setDisplay(errorMessage, 'none');
        }
    }

    public async initialize() {
        this.renderReactStreamView();
        this.updateUI();
    }

    private renderReactStreamView() {
        const host = document.getElementById('react-stream-root');
        if (!host) {
            console.error('react-stream-root element not found');
            return;
        }

        if (!this.reactRoot) {
            this.reactRoot = ReactDOM.createRoot(host);
        }

        const settingsResult = resolveStreamSettings(
            {
                VITE_OMNI_SIGNALING_SERVER: import.meta.env.VITE_OMNI_SIGNALING_SERVER,
                VITE_OMNI_STREAM_WIDTH: import.meta.env.VITE_OMNI_STREAM_WIDTH,
                VITE_OMNI_STREAM_HEIGHT: import.meta.env.VITE_OMNI_STREAM_HEIGHT,
                VITE_OMNI_STREAM_FPS: import.meta.env.VITE_OMNI_STREAM_FPS,
            },
            import.meta.env.PROD
        );

        if (!settingsResult.ok) {
            this.state.streamReady = false;
            this.state.streamFailed = true;
            this.state.errorMessage = settingsResult.error;
            this.updateUI();
            return;
        }

        const settings = settingsResult.settings;
        const streamConfig: DirectConfig = {
            videoElementId: 'remote-video',
            signalingServer: settings.signalingServer,
            width: settings.width,
            height: settings.height,
            fps: settings.fps,
            onStart: (message: StreamEvent) => {
                console.log('Stream start callback:', message);

                if (message.action === EventAction.START) {
                    if (message.status === EventStatus.SUCCESS) {
                        console.log('Stream ready - updating UI');
                        this.state.streamReady = true;
                        this.state.streamFailed = false;
                        this.updateUI();
                    } else if (message.status === EventStatus.ERROR) {
                        console.error('Stream start error:', message.info);
                        this.state.streamFailed = true;
                        this.state.errorMessage = `${message.info || 'Unknown error'}`;
                        this.updateUI();
                    }
                }
            },
            onCustomEvent: (message: unknown) => {
                console.log('Custom event:', message);
            },
            onStop: (message: StreamEvent) => {
                console.log('Stream stopped:', message);
                this.state.streamReady = false;
                this.state.streamFailed = false;
                this.updateUI();
            },
        };

        const viewProps: ViewProps = {
            stream: {
                streamSource: StreamType.DIRECT,
                streamConfig,
            },
        };

        this.reactRoot.render(<OVAppStreamer {...viewProps} />);
    }
}

const app = new StreamingApp();
void app.initialize();
