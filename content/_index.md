---
title: "Welcome to Mengaldo's MathEXLab"

description: "Mathematics and (X)AI for complex systems"
aliases:
  - /research-highlights/
# 1. To ensure Netlify triggers a build on our exampleSite instance, we need to change a file in the exampleSite directory.
theme_version: '2.8.2'
featured_image_mobile: '/main.001/mobile.001.png'
# The picture in the black band at the top of the home page: trajectories of a damped pendulum,
# made by scripts/banner/make_banner.py. `image_narrow` is shown on phones. Remove these three
# lines to show the lab's globe again.
banner:
  image: "/images/banner/pendulum.svg"
  image_narrow: "/images/banner/pendulum-narrow.svg"
cascade:
  featured_image: '/main.001/main_colored_bw.001.png'

sections:
  - id: "what-we-do"
    title: "What We Do"
    intro:
      - "We adopt an interdisciplinary approach for the analysis and forecast of complex systems. Understanding and modeling complex systems require integrating different disciplines with mathematics being the unifying language."
      - "To cite Galileo Galilei , in Il Saggiatore (1623): ‘Philosophy [i.e., natural philosophy or physics] is written in this grand book — I mean the universe — which stands continually open to our gaze, but it cannot be understood unless one first learns to comprehend the language and interpret the characters in which it is written. It is written in the language of mathematics, and its characters are triangles, circles, and other geometrical figures, without which it is humanly impossible to understand a single word of it; without these, one is wandering around in a dark labyrinth.’"
      - "We publish the code behind our papers at [github.com/MathEXLab](https://github.com/MathEXLab)."

# Latest News, the last row of the home page.
#
# `posts` are the LinkedIn posts, newest first. The first three are shown, small, in one row.
# Only posts of the two accounts under `accounts` are shown: the lab's page and the principal
# investigator's profile. Every post names its account under `from`. A post with another name
# there, or with none, is left out, and the build prints a warning.
#
# To add a post: on LinkedIn open the "..." menu of the post and choose "Embed this post".
# Copy the address that follows src= in the code that LinkedIn offers
# (https://www.linkedin.com/embed/feed/update/urn:li:...) and put it under `embed`, in a new
# entry at the top of the list. `link` is optional: the address that "View on LinkedIn" opens,
# if it should differ from the post itself.
#
# `follow` is the row of links under the posts. The lab's videos are no longer shown on the
# home page; the last link leads to the lab's YouTube channel.
news:
  title: "Latest News"
  accounts:
    mathexlab: "MathEXLab"
    gianmarco: "Gianmarco Mengaldo"
  posts:
    - from: "gianmarco"
      embed: "https://www.linkedin.com/embed/feed/update/urn:li:share:7492893653531586563"
      link: "https://www.linkedin.com/posts/gianmarco-m_nature-communications-xai-activity-7492893655716798464-vfTG"
    - from: "gianmarco"
      embed: "https://www.linkedin.com/embed/feed/update/urn:li:share:7473581608567193600"
      link: "https://www.linkedin.com/posts/gianmarco-m_rl-reasoning-activity-7473581610035200001-1GxW"
    - from: "gianmarco"
      embed: "https://www.linkedin.com/embed/feed/update/urn:li:ugcPost:7470744641487667200"
      link: "https://www.linkedin.com/posts/gianmarco-m_job-description-ugcPost-7470744641487667200-3uM_"
    # The three posts that were on the home page until December 2026 (added on 29 October 2026,
    # posted on 28, 26 and 8 October). Their links do not show whose posts they are, so they are
    # switched off. To show one again, move it to the top of the list without the "#" and fill
    # in `from`, if it is a post of one of the two accounts.
    # - from: ""
    #   embed: "https://www.linkedin.com/embed/feed/update/urn:li:share:7521221325902790656"
    #   link: "https://lnkd.in/p/eYMdmPEE"
    # - from: ""
    #   embed: "https://www.linkedin.com/embed/feed/update/urn:li:share:7520409103576399872"
    #   link: "https://lnkd.in/p/eZf3ki3h"
    # - from: ""
    #   embed: "https://www.linkedin.com/embed/feed/update/urn:li:ugcPost:7513933527076241409"
    #   link: "https://lnkd.in/p/eYzF8h9X"
  follow:
    - label: "MathEXLab on LinkedIn"
      url: "https://www.linkedin.com/company/mathexlab"
    - label: "Gianmarco Mengaldo on LinkedIn"
      url: "https://www.linkedin.com/in/gianmarco-m/"
    - label: "MathEXLab on YouTube"
      url: "https://www.youtube.com/@mathexlab"

---
