
import { LitElement, html, css } from 'lit';
import { ApiClient } from '../services/app-client';


export class ChatView extends LitElement
{
    static styles = css`
    :host { display: block; padding: 1rem; }

    .chat-window { border: 1px solid #444; min-height: 300px; padding: 1rem; margin-bottom: 1rem; overflow-y: auto; }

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
                chat_id: null,
                query: text
            }
        );
        console.log(data)

        if (!data) {
            console.error(error);
            this.messages = [ ...this.messages, 'Server: connection failed' ];
        }
        else if (data.status === "ok") {
            console.warn(data.status)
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

    render()
    {
        return html`
    <div class="chat-window">
        ${this.messages.map(msg => html`

        <div class="message">
            <pre>
                ${msg}
            </pre>
        </div>`)}

    </div>

    <div class="controls">
        <input .value=${this.input} @input=${this.onInput} @keydown=${this.onKeyDown} placeholder="Say something..." />
        <button @click=${this.sendMessage}>Send</button>
    </div>`;
    }
}

customElements.define('chat-view', ChatView);
