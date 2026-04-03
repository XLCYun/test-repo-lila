package lila.web
package ui

import lila.ui.*

import ScalatagsTemplate.*

def openGraph(graph: OpenGraph): List[Frag] =
  import graph.*
  val property = attr("property")
  def ogTag(name: String, value: String) =
    meta(
      property := s"og:$name",
      content := value
    )
  def twitterTag(name: String, value: String) =
    meta(
      name := s"twitter:$name",
      content := value
    )
  val ogTags = List(
    "title" -> title,
    "description" -> description,
    "url" -> url.value,
    "type" -> `type`,
    "site_name" -> siteName
  ).map(ogTag) ::: image.map(i => ogTag("image", i.value)).toList
  val twitterCards = List(
    twitterTag("card", "summary_large_image"),
    twitterTag("title", title),
    twitterTag("description", description)
  ) ::: image.map(i => twitterTag("image", i.value)).toList
  ogTags ::: twitterCards
