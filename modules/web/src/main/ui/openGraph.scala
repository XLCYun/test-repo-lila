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
      attr("name") := s"twitter:$name",
      content := value
    )
  val ogTags = List(
    "title" -> title,
    "description" -> description,
    "url" -> url.value,
    "type" -> `type`,
    "site_name" -> siteName
  ).map(ogTag) ::: image.map(i => ogTag("image", i.value)).toList
  val twitterCard = twitterTag("card", if image.isDefined then "summary_large_image" else "summary")
  val twitterTags = List(twitterCard)
  ogTags ::: twitterTags
