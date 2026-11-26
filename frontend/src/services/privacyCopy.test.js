// @vitest-environment jsdom
import { expect, it } from 'vitest';
import pages from '../../../app/seo/public_pages.json';
import { privacyCopy, cookieCopy } from './privacyCopy';
it('keeps React and crawler privacy disclosures identical', () => {
  expect(privacyCopy).toEqual(pages['/privacy'].paragraphs);
  expect(cookieCopy).toEqual(pages['/cookies'].paragraphs);
  expect(privacyCopy.join(' ')).toContain('Advertising is disabled');
  expect(privacyCopy.join(' ')).not.toContain('only aggregated');
});
