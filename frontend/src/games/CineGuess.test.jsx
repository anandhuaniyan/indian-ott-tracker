// @vitest-environment jsdom
import React from "react";
import {
  render,
  screen,
  fireEvent,
  waitFor,
  cleanup,
} from "@testing-library/react";
import { MemoryRouter } from "react-router-dom";
import { beforeEach, afterEach, describe, expect, it, vi } from "vitest";
import CineGuess from "./CineGuess";
import { gameApi } from "./gameApi";
import {
  CINE_MOVIES,
  OTT_PLATFORMS,
  getDailyChallengeMovie,
} from "./cineGuessData";
import { readProfile } from "./progress";

vi.mock("./gameApi", () => ({
  gameApi: {
    leaderboard: vi.fn(),
    personalBest: vi.fn(),
    session: vi.fn(),
    submit: vi.fn(),
  },
}));

vi.mock("../components/Seo", () => ({ default: () => null }));

afterEach(() => {
  cleanup();
});

beforeEach(() => {
  vi.clearAllMocks();
  localStorage.clear();
  gameApi.leaderboard.mockResolvedValue({ leaders: [] });
  gameApi.personalBest.mockResolvedValue({ personal_best: 0 });
  gameApi.session.mockResolvedValue({
    can_submit: true,
    session_token: "test-token-cineguess",
  });
  gameApi.submit.mockResolvedValue({
    personal_best: 3500,
    leaders: [],
    new_personal_best: true,
  });
});

describe("CineGuess OTT Game", () => {
  it("finishes daily with exactly the earned score and no ranked submission", async () => {
    render(
      <MemoryRouter>
        <CineGuess />
      </MemoryRouter>,
    );
    fireEvent.click(screen.getByText(/Daily Cine Clue/i));
    fireEvent.click(screen.getByRole("button", { name: /Start Screening/i }));
    const movie = getDailyChallengeMovie();
    fireEvent.change(screen.getByLabelText("Guess movie title"), {
      target: { value: movie.title },
    });
    fireEvent.click(screen.getByRole("button", { name: /Submit Guess/ }));
    fireEvent.click(
      screen.getByRole("button", {
        name: OTT_PLATFORMS.find((p) => p.key === movie.platformKey).iconText.trim(),
        exact: true,
      }),
    );
    fireEvent.click(
      screen.getByRole("button", { name: /See Final Box Office/ }),
    );
    await waitFor(() =>
      expect(readProfile().games["cine-guess"]?.best).toBe(1500),
    );
    expect(gameApi.session).not.toHaveBeenCalled();
    expect(gameApi.submit).not.toHaveBeenCalled();
    expect(readProfile().games["cine-guess"].medals).toBe(3);
  });
  it("submits the five-film score once without adding the final round twice", async () => {
    render(
      <MemoryRouter>
        <CineGuess />
      </MemoryRouter>,
    );
    fireEvent.click(screen.getByRole("button", { name: /Start Screening/i }));
    await waitFor(() => expect(gameApi.session).toHaveBeenCalled());
    for (let i = 0; i < 5; i++) {
      const quote = document.querySelector(".cg-tagline-quote").textContent;
      const movie = CINE_MOVIES.find((m) => quote.includes(m.tagline));
      fireEvent.change(screen.getByLabelText("Guess movie title"), {
        target: { value: movie.title },
      });
      fireEvent.click(screen.getByRole("button", { name: /Submit Guess/ }));
      fireEvent.click(
        screen.getByRole("button", {
          name: OTT_PLATFORMS.find((p) => p.key === movie.platformKey).iconText.trim(),
          exact: true,
        }),
      );
      fireEvent.click(
        screen.getByRole("button", {
          name: i < 4 ? /Next Film/ : /See Final Box Office/,
        }),
      );
    }
    await waitFor(() => expect(gameApi.submit).toHaveBeenCalledTimes(1));
    expect(readProfile().games["cine-guess"].best).toBe(9500);
    expect(gameApi.submit.mock.calls[0]).toContain(9500);
  });
  it("renders welcome screen with modes and starts game", async () => {
    render(
      <MemoryRouter>
        <CineGuess />
      </MemoryRouter>,
    );

    expect(screen.getByText(/Indian Cinema Detective/i)).toBeInTheDocument();
    expect(screen.getByText(/Blockbuster Showdown/i)).toBeInTheDocument();
    expect(screen.getByText(/Daily Cine Clue/i)).toBeInTheDocument();

    const startBtn = screen.getByRole("button", { name: /Start Screening/i });
    fireEvent.click(startBtn);

    // Should transition to playing state
    expect(screen.getByText(/Film Reel/i)).toBeInTheDocument();
    expect(screen.getByText(/Clue 2: Film Specs/i)).toBeInTheDocument();
    expect(screen.getByPlaceholderText(/Type movie name/i)).toBeInTheDocument();
  });

  it("handles autocomplete suggestions and allows submitting a movie guess", async () => {
    render(
      <MemoryRouter>
        <CineGuess />
      </MemoryRouter>,
    );

    // Start Daily Cine Clue mode for deterministic movie
    fireEvent.click(screen.getByText(/Daily Cine Clue/i));
    fireEvent.click(screen.getByRole("button", { name: /Start Screening/i }));

    const input = screen.getByPlaceholderText(/Type movie name/i);
    fireEvent.change(input, { target: { value: "Manjummel" } });

    // Should show autocomplete suggestion
    expect(await screen.findByRole("option")).toBeInTheDocument();
    expect(screen.getByText("Manjummel Boys")).toBeInTheDocument();

    // Clicking suggestion or submitting guess
    fireEvent.click(screen.getByText("Manjummel Boys"));
  });

  it("unlocks progressive clues when unlock button is clicked", () => {
    render(
      <MemoryRouter>
        <CineGuess />
      </MemoryRouter>,
    );

    fireEvent.click(screen.getByRole("button", { name: /Start Screening/i }));

    const unlockBtns = screen.getAllByRole("button", {
      name: /Unlock \(-250 pts\)/i,
    });
    fireEvent.click(unlockBtns[0]);

    // Specs should now be visible
    expect(screen.getByText(/Cinema/i)).toBeInTheDocument();
  });

  it("allows using the cast hint lifeline", () => {
    render(
      <MemoryRouter>
        <CineGuess />
      </MemoryRouter>,
    );

    fireEvent.click(screen.getByRole("button", { name: /Start Screening/i }));

    const hintBtn = screen.getByRole("button", { name: /Cast Hint/i });
    fireEvent.click(hintBtn);

    expect(screen.getByText(/Directed by:/i)).toBeInTheDocument();
  });

  it("allows skipping a reel using the skip lifeline", async () => {
    render(
      <MemoryRouter>
        <CineGuess />
      </MemoryRouter>,
    );

    // Use daily mode so 1 skip ends the game
    fireEvent.click(screen.getByText(/Daily Cine Clue/i));
    fireEvent.click(screen.getByRole("button", { name: /Start Screening/i }));

    const skipBtn = screen.getByRole("button", { name: /Skip Reel/i });
    fireEvent.click(skipBtn);

    // Game should complete and show game over screen
    expect(await screen.findByText(/SCREENING COMPLETE/i)).toBeInTheDocument();
    expect(screen.getByText(/Copy Result Card/i)).toBeInTheDocument();
  });
});
