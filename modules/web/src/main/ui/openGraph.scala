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
  List(
    "title" -> title,
    "description" -> description,
    "url" -> url.value,
    "type" -> `type`,
    "site_name" -> siteName
  ).map(tag) ::: image.map(i => tag("image", i.value)).toList

def twitterCard(graph: OpenGraph): List[Frag] =
  import graph.*
  def tag(name: String, value: String) =
    meta(
      attr("name") := s"twitter:$name",
      content := value
    )
  List(
    "card" -> "summary_large_image",
    "title" -> title,
    "description" -> description
  ).map(tag) ::: image.map(i => tag("image", i.value)).toList
