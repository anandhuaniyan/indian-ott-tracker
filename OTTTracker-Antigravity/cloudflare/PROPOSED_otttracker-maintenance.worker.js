/**
 * PROPOSAL ONLY — DO NOT DEPLOY.
 *
 * The deployed Worker's exact maintenance HTML/game source was not available
 * in this repository. Keep the deployed `maintenanceResponse()` implementation
 * byte-for-byte and use only this fetch wrapper if the Worker is later brought
 * under source control. The route controller does not require a Worker deploy.
 */

export default {
  async fetch(request, env, ctx) {
    try {
      const originResponse = await fetch(request);
      if (originResponse.ok) {
        return originResponse;
      }
      return maintenanceResponse(request, originResponse.status);
    } catch (error) {
      return maintenanceResponse(request, 503);
    }
  },
};

/*
 * REQUIRED BEFORE THIS FILE CAN BE DEPLOYED:
 * Copy the existing deployed maintenanceResponse() function and all associated
 * HTML, CSS, JavaScript, assets, and game logic below without modification.
 * It is intentionally not reconstructed from screenshots or guesses.
 */
function maintenanceResponse() {
  throw new Error("Preserved deployed maintenance page/game source is required");
}
