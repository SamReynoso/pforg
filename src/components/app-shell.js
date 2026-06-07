// 
//
//


import { LitElement, html, css } from 'lit';
import './chat-view.js';

export class AppShell extends LitElement {

  static styles = css`
    :host {
        width: 600px;
        display: block;
        padding: 1rem;
    }
  `;

  render() {

    return html`
    <h2>PfChat</h2>
      <nav>
        <a href="index.html">Home</a>
      </nav>

      <chat-view></chat-view>
    `;

  }
}

customElements.define('app-shell', AppShell);
