package lila.web
package ui

import lila.ui.*

import ScalatagsTemplate.*

def openGraph(graph: OpenGraph): List[Frag] =
  import graph.*
  val property = attr("property")
  def tag(name: String, value: String) =
    meta(
      property := s"og:$name",
      content := value
    )
  def twitterTag(name: String, value: String) =
    meta(
      attr("name") := s"twitter:$name",
      content := value
    )
  val ogTags = List(
    "title" -> title,
    "description" -> description,
    "url" -> url.value,
    "type" -> `type`,
    "site_name" -> siteName
  ).map(tag) ::: image.map(i => tag("image", i.value)).toList
  val twitterTags = List(
    twitterTag("card", if image.isDefined then "summary_large_image" else "summary"),
    twitterTag("site", "@lichess"),
    twitterTag("title", title),
    twitterTag("description", description)
  ) ::: image.map(i => twitterTag("image", i.value)).toList
  ogTags ::: twitterTags
