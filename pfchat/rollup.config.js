// rollup.config.js
import resolve from '@rollup/plugin-node-resolve';

export default
{
  input: 'src/app.js',

  output:
    {
        file: 'www/dist/bundle.js',
        format: 'es',
        sourcemap: true,
    },

  plugins: [
    resolve(),
  ]
};
