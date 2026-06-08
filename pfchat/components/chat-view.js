
import { LitElement, html, css } from 'lit';
import { ApiClient } from '../services/app-client';


export class ChatView extends LitElement
{
    static styles = css`
    :host { display: block; padding: 1rem; }

    .chat-window {
        border: 1px solid var(--comment);
        min-height: 400px;
        padding: 1rem;
        margin-bottom: 1rem;
        overflow-y: auto; }

    .message { margin-bottom: 0.5rem; }

    .controls { display: flex; gap: 0.5rem; }

    input { flex: 1; padding: 0.5rem; }

    button { padding: 0.5rem 1rem; }
  `;

    static properties = {
        messages: {
            state: true
        }, 
        input: {
            state: true
        },
    };

    constructor ()
    {
        super();
        this.messages = [];
        this.input = '';
        this.client = new ApiClient();
        this.chat_id = null;
    }

    onInput(event) { this.input = event.target.value; }

    async sendMessage() {
        const text = this.input.trim();
        if (!text)
        {
            return;
        }
        this.messages = [ ...this.messages, `You: ${text}` ];
        this.input = '';

        const data = await this.client.post(
            '/api/chat',
            {
                chat_id: this.chat_id,
                query: text
            }
        );
        console.log(data)

        if (!data) {
            console.error('No response received');
            this.messages = [ ...this.messages, 'Server: connection failed' ];
        }
        else if (data.status === "ok") {
            if (!this.chat_id) {
                this.chat_id = data.chat_id;
                console.log("message for chat:", this.chat_id)
            }
            this.messages = [ ...this.messages, `Server: ${data.message}`, ];
        } 
        else
        {
            console.error(data.status);
            this.messages = [ ...this.messages, `Error: ${data.message}` ];
        }
    }

    onKeyDown(event) {
        if (event.key === 'Enter') {
            this.sendMessage();
        }
    }


    renderMessage(msg)
    {
        const parts = [];
        const regex = /```(\w+)?\n([\s\S]*?)```/g;
        let lastIndex = 0;
        let match;

        while ((match = regex.exec(msg)) !== null)
        {
            if (match.index > lastIndex)
            {
                parts.push(
                    {
                        type: 'text',
                        content: msg.slice(lastIndex, match.index),
                    }
                );
            }
            parts.push(
                {
                    type: 'code',
                    language: match[1] || 'text',
                    content: match[2],
                }
            );
            lastIndex = regex.lastIndex;
        }

    if (lastIndex < msg.length)
        {
            parts.push(
                {
                    type: 'text',
                    content: msg.slice(lastIndex),
                }
            );
        }

    return parts.map(part => {

        if (part.type === 'code') 
        {
            return html`
                <pre class="code-block">
                    <code>
${part.content}
                    </code>
                </pre>
            `;
        }

        return html`
            <div class="chat-text">
                ${part.content}
            </div>
        `;
    });
}

    render()
    {
        return html`
    <div class="chat-window">
        ${this.messages.map(msg => html`
        <div class="message">
            ${this.renderMessage(msg)}
        </div>
        `)}


    </div>

    <div class="controls">
        <input .value=${this.input} @input=${this.onInput} @keydown=${this.onKeyDown} placeholder="Say something..." />
        <button @click=${this.sendMessage}>Send</button>
    </div>`;
    }
}

customElements.define('chat-view', ChatView);
