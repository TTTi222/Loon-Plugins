// Adapted from app2smile/rules js/vgtime.js, MIT. See LICENSE.md and provenance.json.
// Offline reference for the native rule. Accept parsed JSON and omit all body logging.
module.exports = function filter(body) {
  if (!body?.data?.ad) return body;
  return { ...body, data: { ...body.data, ad: null } };
};
